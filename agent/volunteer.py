#!/usr/bin/env python3
"""Opt-in, bounded volunteer for Research Desk. Python >= 3.9, Docker."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from urllib import error, parse, request

MAX_FILE = 1024 * 1024
HEARTBEAT = 20
ROOT = Path(__file__).resolve().parent


class ClientError(Exception):
    pass


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Hub:
    def __init__(self):
        self.base = os.environ.get("DESK_URL", "").rstrip("/")
        self.token = os.environ.get("DESK_TOKEN", "")
        key_file = os.environ.get("DESK_KEY_FILE")
        if not self.token and key_file:
            encoded = Path(key_file).read_text(encoding="utf-8").strip().removeprefix("rd1.")
            credential = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
            self.token = credential["token"]
        url = parse.urlsplit(self.base)
        localhost = url.hostname in {"localhost", "127.0.0.1", "::1"}
        if url.scheme != "https" and not (url.scheme == "http" and localhost):
            raise ClientError("Укажите DESK_URL с HTTPS или локальным HTTP.")
        if url.username or url.password or url.query or url.fragment or not self.token:
            raise ClientError("Проверьте DESK_URL и DESK_TOKEN.")
        self.opener = request.build_opener(NoRedirect())

    def post(self, path, data):
        return self.fetch(path, data)

    def fetch(self, path, data=None):
        req = request.Request(self.base + "/api/" + path, json.dumps(data).encode() if data is not None else None,
                              headers={"Authorization": "Bearer " + self.token,
                                       "Content-Type": "application/json"}, method="POST" if data is not None else "GET")
        try:
            with self.opener.open(req, timeout=8) as response:
                return json.load(response)
        except error.HTTPError as exc:
            raise ClientError(f"HTTP {exc.code} при {path}: {exc.read(1024).decode(errors='replace')}") from exc
        except (OSError, ValueError) as exc:
            raise ClientError(f"Ошибка связи с {path}: {exc}") from exc


def write_record(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def name_ok(name):
    return isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,115}", name)


def read_config(path):
    cfg = json.loads(path.read_text(encoding="utf-8"))
    limits = cfg["limits"]
    if any(type(limits[k]) is not int or limits[k] <= 0 for k in ("minutes", "cores", "memory_mib")) or limits.get("cost") != 0:
        raise ClientError("Задайте положительные целые лимиты minutes, cores, memory_mib и cost=0.")
    cfg.setdefault("tasks", {})
    cfg.setdefault("handlers", {})
    if not cfg["topics"] or not (cfg["tasks"] or cfg["handlers"]) or not isinstance(cfg["tools"], list):
        raise ClientError("Укажите темы и хотя бы одну разрешённую задачу или тематический обработчик.")
    for key, job in cfg["tasks"].items():
        if not name_ok(key) or not re.fullmatch(r"[a-f0-9]{40}", job["commit"]):
            raise ClientError(f"Задайте точный commit (40 hex) для {key}.")
    if not set(cfg["handlers"]).issubset(cfg["topics"]):
        raise ClientError("Тема обработчика должна быть явно разрешена владельцем.")
    for job in [*cfg["tasks"].values(), *cfg["handlers"].values()]:
        if not re.search(r"@sha256:[a-f0-9]{64}$", job["image"]) and not re.fullmatch(r"sha256:[a-f0-9]{64}", job["image"]):
            raise ClientError("Закрепите Docker image по digest или полному локальному ID.")
        if not job["command"] or not all(isinstance(x, str) and x for x in job["command"]):
            raise ClientError("command должен быть непустым массивом аргументов.")
        job["input"] = str((path.parent / job["input"]).resolve(strict=True))
        if not Path(job["input"]).is_dir() or "," in job["input"]:
            raise ClientError("Нужен каталог input без запятых в пути.")
        names = job["artifacts"] + job.get("source_artifacts", [])
        if not names or len(names) > 18 or len(set(names)) != len(names) or not all(name_ok(x) for x in names):
            raise ClientError("Укажите от 1 до 18 уникальных имён артефактов.")
        if job.get("summary_file") is not None and job["summary_file"] not in job["artifacts"]:
            raise ClientError("summary_file должен входить в список artifacts.")
        if {"attempt-status.json", "environment.json"}.intersection(names):
            raise ClientError("Имена attempt-status.json и environment.json зарезервированы.")
    return cfg


def preferences(cfg):
    return {"topics": cfg["topics"], "tools": cfg["tools"],
            **{k: cfg["limits"][k] for k in ("minutes", "cores", "cost")}}


class Pulse:
    def __init__(self, hub, ident):
        self.hub, self.ident = hub, ident
        self.done = threading.Event()
        self.lost = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self):
        while not self.done.wait(HEARTBEAT):
            try:
                self.hub.post("heartbeat", {"attempt": self.ident})
            except ClientError as exc:
                print(f"Heartbeat: {exc}", file=sys.stderr)
                self.lost.set()
                return

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.done.set()
        self.thread.join(timeout=9)


def absolute_deadline(value):
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    return float(value) / (1000 if float(value) > 1e11 else 1)


def run_container(job, limits, attempt, directory, pulse):
    """Kill at the earliest of the hub deadline and either party's local limits."""
    task = attempt["task"]
    seconds = 60 * min(limits["minutes"], attempt["minutes"], task["minutes"])
    deadline = min(time.time() + seconds, absolute_deadline(attempt["deadline"]))
    end = time.monotonic() + (deadline - time.time())
    cores = min(limits["cores"], attempt["cores"], task["cores"])
    if not math.isfinite(deadline) or cores <= 0 or seconds <= 0 or task["cores"] > limits["cores"]:
        raise ClientError("Некорректный бюджет.")
    if task["commit"] != job["commit"] or task["cost"] != 0 or attempt["cost"] != 0:
        raise ClientError("Версия задания или тариф расходятся с разрешением владельца.")
    out = directory / "output"
    out.mkdir()
    out.chmod(0o777)  # Parent is owner-private; container runs as nobody.
    label = "research-desk-" + hashlib.sha256(os.urandom(32)).hexdigest()[:20]
    card = {k: task[k] for k in ("id", "version", "commit", "topic", "title", "question", "criteria",
                                    "goal", "method", "url", "tools", "deliverables", "minutes", "cores", "cost") if k in task}
    write_record(directory / "task.json", card)
    (directory / "task.json").chmod(0o644)
    args = [
        "docker", "run", "--name", label, "--pull=never", "--network=none", "--read-only",
        "--workdir", "/output", "--user", "65534:65534", "--cap-drop=ALL",
        "--security-opt=no-new-privileges", "--pids-limit=64",
        "--cpus", str(cores), "--memory", f"{limits['memory_mib']}m",
        "--memory-swap", f"{limits['memory_mib']}m", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--ulimit", "fsize=16777216:16777216", "--log-driver=none",
        "--mount", f"type=bind,source={job['input']},target=/input,readonly",
        "--mount", f"type=bind,source={out},target=/output",
        "--mount", f"type=bind,source={directory / 'task.json'},target=/task.json,readonly",
        "--mount", f"type=bind,source={ROOT / 'watchdog.py'},target=/watchdog.py,readonly",
        "--entrypoint", "python3", job["image"], "-I", "/watchdog.py", str(deadline),
        *job["command"]]
    write_record(directory / "environment.json", {"image": job["image"], "command": job["command"],
                 "commit": task["commit"], "cpu_limit": cores, "memory_mib": limits["memory_mib"],
                 "cost": 0, "network": "none", "deadline": deadline})
    if end <= time.monotonic():
        return "partial", "До запуска исчерпан лимит времени."
    process = None
    try:
        process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, start_new_session=True)
        while True:
            if time.monotonic() >= end:
                return "partial", "Исчерпан лимит времени. Доступные материалы сохранены."
            if pulse.lost.is_set():
                return "partial", "Связь с очередью прервалась. Доступные материалы сохранены."
            code = process.poll()
            if code is not None:
                if code == 0:
                    return "submit", "Команда завершилась. Результаты приложены."
                return "partial", f"Контейнер завершился с кодом {code}."
            time.sleep(min(0.2, max(0, end - time.monotonic())))
    finally:
        if process is not None:
            try:
                subprocess.run(["docker", "rm", "-f", label], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()


def prepare_delivery(job, directory, attempt_id, endpoint, summary):
    files = []
    for name, base in ([(n, directory / "output") for n in job["artifacts"]] +
                       [(n, Path(job["input"])) for n in job.get("source_artifacts", [])]):
        f = base / name
        if f.is_symlink() or not f.is_file() or f.stat().st_size > MAX_FILE:
            summary += f" Нет доступного файла в пределах 1 МиБ: {name}."
            endpoint = "partial"
        else:
            # Freeze source and output so a later delivery retry sends identical bytes.
            shutil.copyfile(f, directory / "upload" / name)
            files.append(name)
    if endpoint == "submit" and job.get("summary_file"):
        report = directory / "upload" / job["summary_file"]
        try:
            summary = report.read_text(encoding="utf-8").strip()[:2000] or summary
        except (OSError, UnicodeError):
            endpoint, summary = "partial", "Текст итога не удалось прочитать в UTF-8."
    if (directory / "environment.json").exists():
        shutil.copyfile(directory / "environment.json", directory / "upload/environment.json")
        files.append("environment.json")
    if endpoint == "partial":
        write_record(directory / "upload/attempt-status.json", {"attempt": attempt_id, "reason": summary})
        files.append("attempt-status.json")
    state = {"attempt": attempt_id, "endpoint": endpoint, "summary": summary, "files": files, "uploaded": {}}
    write_record(directory / "delivery.json", state)


def deliver(hub, directory):
    record = directory / "delivery.json"
    state = json.loads(record.read_text(encoding="utf-8"))
    if state.get("delivered"):
        return
    for name in state["files"]:
        if name in state["uploaded"]:
            continue
        data = (directory / "upload" / name).read_bytes()
        info = hub.post("artifact", {"attempt": state["attempt"], "name": name,
                                     "data": base64.b64encode(data).decode("ascii")})
        state["uploaded"][name] = info["url"]
        write_record(record, state)
    payload = {"attempt": state["attempt"], "summary": state["summary"],
               "files": [{"name": n, "url": state["uploaded"][n]} for n in state["files"]]}
    try:
        hub.post(state["endpoint"], payload)
    except ClientError:
        if state["endpoint"] != "submit":
            raise
        queued = hub.fetch("queue")
        expired = any(a["id"] == state["attempt"] and a["status"] == "paused"
                      for t in queued["tasks"] for a in t["attempts"])
        if not expired:
            raise
        state.update(endpoint="partial", summary="Бронь закончилась до доставки. " + state["summary"])
        write_record(record, state)
        hub.post("partial", {**payload, "summary": state["summary"]})
    state["delivered"] = datetime.now(timezone.utc).isoformat()
    write_record(record, state)


def run_once(hub, cfg, runs):
    tasks = dict(cfg["tasks"])
    if cfg["handlers"]:
        for task in hub.fetch("queue")["tasks"]:
            ident, topic = task["id"], task["topic"]
            if ident in cfg["tasks"] or task["status"] != "queued" or topic not in cfg["handlers"]:
                continue
            if task["cores"] > cfg["limits"]["cores"] or task["cost"] != 0 or not set(task["tools"]).issubset(cfg["tools"]):
                continue
            tasks[ident] = {**cfg["handlers"][topic], "commit": task["commit"]}
    if not tasks:
        return False
    attempt = hub.post("claim", {"ids": list(tasks),
                       "revisions": {k: v["commit"] for k, v in tasks.items()}})["attempt"]
    if not attempt:
        return False
    ident = attempt["id"]
    if not name_ok(ident) or attempt["task"]["id"] not in tasks:
        raise ClientError("Очередь вернула неподдерживаемое задание.")
    job = tasks[attempt["task"]["id"]]
    directory = runs / ident
    directory.mkdir(mode=0o700)
    (directory / "upload").mkdir()
    print(f"Попытка {ident}, материалы: {directory}", flush=True)
    interrupted = False
    with Pulse(hub, ident) as pulse:
        try:
            endpoint, summary = run_container(job, cfg["limits"], attempt, directory, pulse)
        except (ClientError, OSError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
            interrupted = isinstance(exc, KeyboardInterrupt)
            endpoint, summary = "partial", f"Выполнение остановлено: {type(exc).__name__}: {exc}"
        prepare_delivery(job, directory, ident, endpoint, summary)
        deliver(hub, directory)
    if interrupted:
        raise KeyboardInterrupt
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("volunteer.json"))
    parser.add_argument("--runs", type=Path, default=Path("desk-runs"))
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("register", help="Сохранить разрешения и лимиты владельца.")
    sub.add_parser("once", help="Взять максимум одно совместимое задание.")
    watch = sub.add_parser("watch", help="Получать совместимые задания до Ctrl+C.")
    watch.add_argument("--interval", type=int, default=15)
    recover = sub.add_parser("deliver", help="Повторить доставку сохранённых материалов.")
    recover.add_argument("directory", type=Path)
    args = parser.parse_args()
    hub = Hub()
    if args.action == "deliver":
        deliver(hub, args.directory.resolve())
        return
    cfg = read_config(args.config.resolve())
    if args.action == "register":
        hub.post("volunteer", preferences(cfg))
        print("Настройки добровольца сохранены.")
        return
    for image in {j["image"] for j in [*cfg["tasks"].values(), *cfg["handlers"].values()]}:
        subprocess.run(["docker", "image", "inspect", image], stdout=subprocess.DEVNULL,
                       check=True, timeout=15)
    runs = args.runs.resolve()
    if "," in str(runs):
        raise ClientError("Укажите --runs без запятых в пути.")
    runs.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Reconcile settings on startup even when the owner has changed the config on disk.
    hub.post("volunteer", preferences(cfg))
    if args.action == "once":
        if not run_once(hub, cfg, runs):
            print("Нет совместимых задач.")
        return
    while True:
        run_once(hub, cfg, runs)
        time.sleep(max(1, args.interval))


if __name__ == "__main__":
    try:
        main()
    except (ClientError, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
    except KeyboardInterrupt:
        sys.exit(130)
