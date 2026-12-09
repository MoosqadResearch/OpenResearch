#!/usr/bin/env python3
"""Prepare or run exactly one merged scifact-cutoff task in the public pilot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

from recipe.dataset import ARCHIVE_SHA256
from volunteer import ClientError, Hub, USER_AGENT

HUB = "https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site"
REPO = "moosqadresearch/openresearch"
TASK = "scifact-cutoff"
CARD_DIGEST = "2f3e5c455f9d4910c5cb9821a028135120832fd08a43502b7dae2b5d8860034e"
ARCHIVE = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
IMAGE = "python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
HERE = Path(__file__).resolve().parent
RECIPES = ("cutoff.py", "scoring.py", "dataset.py", "reference.py", "review.py")


def git(*args):
    return subprocess.check_output(["git", "-C", str(HERE), *args])


def check_queue():
    req = urllib.request.Request(HUB + "/api/queue?view=english", headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        queue = json.load(resp)
    if queue["repository"].lower() != REPO:
        raise ValueError("Unexpected pilot repository.")
    matches = [task for task in queue["tasks"] if task["id"] == TASK and task["status"] != "archived"]
    if len(matches) != 1:
        raise ValueError("The merged scifact-cutoff proposal is not in the live queue yet.")
    task = matches[0]
    sha = task["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Invalid merged commit.")
    expected = f"https://github.com/{REPO}/blob/{sha}/tasks/{TASK}.md"
    if task["url"].lower() != expected:
        raise ValueError("The public queue points to a different source.")
    # Check the independently available, immutable card in the person's local checkout.
    card = git("show", sha + ":tasks/" + TASK + ".md")
    if hashlib.sha256(card).hexdigest() != CARD_DIGEST:
        raise ValueError("The reviewed protocol changed. Update the recipe before offering resources.")
    data = card.decode()
    match = re.match(r"\s*```json\s*\n([\s\S]*?)\n```", data)
    if not match:
        raise ValueError("Expected a JSON task card at the merged commit.")
    spec = json.loads(match.group(1))
    if "translations" in task and task["translations"] != spec.get("translations"):
        raise ValueError("The translation record differs from the reviewed card.")
    # A pre-localization hub returns the original card. New hubs may promote the
    # reviewed English text to top-level fields. All resource and role metadata
    # match the same pinned source in both representations.
    original = {k: v for k, v in spec.items() if k != "translations"}
    if "method" in task:
        original["method"] = data[match.end():].strip()
    approved_english = {**original, **spec.get("translations", {}).get("en", {})}
    if not any(all(type(task.get(k)) is type(v) and task[k] == v for k, v in candidate.items())
               for candidate in (original, approved_english)):
        raise ValueError("The queue does not match a reviewed representation of the committed task.")
    if task["reviewer"] != "alexandersmetannikov" or task["topic"] != "search" or task["tools"] != ["python"] or (
        task["minutes"], task["cores"], task["cost"]) != (30, 1, 0):
        raise ValueError("This recipe supports only the registered 30-minute, 1-CPU SciFact protocol.")
    return task


def dataset_file(path):
    cached = path / "scifact.zip"
    if cached.exists() and hashlib.sha256(cached.read_bytes()).hexdigest() == ARCHIVE_SHA256:
        return
    supplied = os.environ.get("SCIFACT_ARCHIVE")
    with tempfile.NamedTemporaryFile(dir=path, delete=False) as dest:
        tmp = Path(dest.name)
        try:
            if supplied:
                with Path(supplied).open("rb") as src:
                    shutil.copyfileobj(src, dest)
            else:
                download = urllib.request.Request(ARCHIVE, headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(download, timeout=60) as src:
                    shutil.copyfileobj(src, dest)
            dest.flush()
            if hashlib.sha256(tmp.read_bytes()).hexdigest() != ARCHIVE_SHA256:
                raise ValueError("SciFact archive digest mismatch.")
            tmp.chmod(0o644)
            tmp.replace(cached)
        finally:
            tmp.unlink(missing_ok=True)


def prepare(task):
    # The recipe may be committed separately from the card. Record both revisions.
    recipe_sha = git("rev-parse", "HEAD").decode().strip()
    path = HERE / ".local" / task["commit"] / recipe_sha
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    inp = path / "input"
    inp.mkdir(exist_ok=True)
    for name in RECIPES:
        (inp / name).write_bytes(git("show", recipe_sha + ":agent/recipe/" + name))
    (inp / "recipe-revision.txt").write_text(recipe_sha + "\n", encoding="utf-8")
    dataset_file(inp)
    if subprocess.run(["docker", "image", "inspect", IMAGE], stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL).returncode:
        subprocess.run(["docker", "pull", IMAGE], check=True)
    cfg = {"topics": ["search"], "tools": ["python"],
           "limits": {"minutes": 30, "cores": 1, "cost": 0, "memory_mib": 512},
           "tasks": {TASK: {
               "commit": task["commit"], "image": IMAGE, "input": "input",
               "command": ["python3", "/input/cutoff.py", "/input/scifact.zip", "/output"],
               "artifacts": ["outcomes.tsv", "rankings.tsv", "summary.json", "report.txt"],
               "source_artifacts": ["cutoff.py", "scoring.py", "dataset.py", "recipe-revision.txt"],
               "summary_file": "report.txt"}}}
    config = path / "volunteer.json"
    config.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "once"])
    args = parser.parse_args()
    task = check_queue()
    if args.action == "once":
        if task["status"] != "queued":
            raise ValueError("This task does not currently have an open attempt.")
        if not os.environ.get("DESK_KEY_FILE") or not Path(os.environ["DESK_KEY_FILE"]).is_file():
            raise ValueError("Set DESK_KEY_FILE to your own volunteer credential.")
        os.environ["DESK_URL"] = HUB
        os.environ.pop("DESK_TOKEN", None)
        me = Hub().fetch("queue?view=english").get("me")
        if not me or me.lower() in {task["author"].lower(), task["reviewer"].lower()}:
            raise ValueError("This pilot invitation is for a volunteer other than the author or reviewer.")
    config = prepare(task)
    print("Prepared:", TASK, task["commit"], "—", config, flush=True)
    if args.action == "once":
        subprocess.run([sys.executable, str(HERE / "volunteer.py"), "--config", str(config),
                        "--runs", str(config.parent / "runs"), "once"], check=True)


if __name__ == "__main__":
    try:
        main()
    except (ClientError, KeyError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
