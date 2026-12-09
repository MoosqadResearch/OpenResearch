"""Compare the first five and first ten results of an identical retrieval run."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from dataset import ARCHIVE_SHA256, load
from scoring import rank_field


def run(archive, output):
    docs, queries, labels = load(archive)
    output.mkdir(parents=True, exist_ok=True)
    fields = ("title", "combined")
    rankings = {field: rank_field(docs, queries, field == "combined") for field in fields}
    counts = {field: Counter() for field in fields}
    with (output / "rankings.tsv").open("w", newline="", encoding="utf-8") as rf, \
            (output / "outcomes.tsv").open("w", newline="", encoding="utf-8") as hf:
        ranked = csv.writer(rf, delimiter="\t", lineterminator="\n")
        outcomes = csv.writer(hf, delimiter="\t", lineterminator="\n")
        ranked.writerow(["query_id", "title_top10", "combined_top10"])
        outcomes.writerow(["query_id", "field", "hit_at_10", "hit_at_5", "change"])
        for qid in sorted(queries):
            ranked.writerow([qid] + [" ".join(map(str, rankings[field][qid])) for field in fields])
            for field in fields:
                ten = rankings[field][qid]
                at10 = bool(labels[qid].intersection(ten))
                at5 = bool(labels[qid].intersection(ten[:5]))
                if at10 == at5:
                    change = "stable_hit" if at5 else "stable_miss"
                else:
                    change = "gained" if at5 else "lost"
                counts[field]["hit_at_10"] += at10
                counts[field]["hit_at_5"] += at5
                counts[field][change] += 1
                outcomes.writerow([qid, field, int(at10), int(at5), change])
    n = len(queries)
    summary = {"archive_sha256": ARCHIVE_SHA256, "queries": n, "corpus": len(docs), "fields": {}}
    report = [f"SciFact — {n} tests on this pinned corpus and BM25 configuration."]
    for field in fields:
        c = counts[field]
        stats = {k: c[k] for k in ("hit_at_10", "hit_at_5", "lost", "gained", "stable_hit", "stable_miss")}
        stats["delta_pp"] = round(100 * (c["hit_at_5"] - c["hit_at_10"]) / n, 6)
        summary["fields"][field] = stats
        report.append(f"{field}: Hit@10 {c['hit_at_10']}/{n}; Hit@5 {c['hit_at_5']}/{n}; "
                      f"change {stats['delta_pp']:+.6f} pp; lost {c['lost']}, gained {c['gained']}, "
                      f"stable hits {c['stable_hit']}, stable misses {c['stable_miss']}.")
    report.append("The top five are a prefix of the top ten. Conclusions apply to this test and its relevance labels.")
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (output / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.archive, args.output)
