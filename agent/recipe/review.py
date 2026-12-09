"""Review an untrusted result bundle without executing its code."""
import argparse
import csv
import json
import sys
from pathlib import Path

from dataset import ARCHIVE_SHA256, load
from reference import check_reference, read_rankings


def verify(archive, directory):
    docs, questions, truth = load(archive)
    ranks = read_rankings(directory / "rankings.tsv", set(questions), set(docs))
    seen = {}
    with (directory / "outcomes.tsv").open(encoding="utf-8", newline="") as src:
        rows = csv.DictReader(src, delimiter="\t")
        if rows.fieldnames != ["query_id", "field", "hit_at_10", "hit_at_5", "change"]:
            raise ValueError("unexpected outcomes.tsv columns")
        for row in rows:
            key = (int(row["query_id"]), row["field"])
            if key in seen or None in row:
                raise ValueError("duplicate key or additional field in outcomes.tsv")
            seen[key] = (row["hit_at_10"], row["hit_at_5"], row["change"])
    fields = ("title", "combined")
    if set(seen) != {(qid, field) for qid in questions for field in fields}:
        raise ValueError("incomplete or extra query/field coverage in outcomes.tsv")
    expected = {"archive_sha256": ARCHIVE_SHA256, "queries": len(questions),
                "corpus": len(docs), "fields": {}}
    for index, field in enumerate(fields):
        check_reference(docs, questions, ranks, index)
        h5 = set()
        h10 = set()
        for q in questions:
            relevant_positions = [i for i, d in enumerate(ranks[q][index], 1) if d in truth[q]]
            if relevant_positions:
                h10.add(q)
                if min(relevant_positions) <= 5:
                    h5.add(q)
            classification = "stable_hit" if q in h5 else ("lost" if q in h10 else "stable_miss")
            if seen[q, field] != (str(int(q in h10)), str(int(q in h5)), classification):
                raise ValueError(f"incorrect hit or transition for {q} ({field})")
        expected["fields"][field] = {
            "hit_at_10": len(h10), "hit_at_5": len(h5), "lost": len(h10 - h5),
            "gained": len(h5 - h10), "stable_hit": len(h5 & h10),
            "stable_miss": len(set(questions) - h5 - h10),
            "delta_pp": round(100 * (len(h5) - len(h10)) / len(questions), 6)}
    got = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    if expected != got:
        raise ValueError("summary disagrees with independent calculation")
    if not (directory / "report.txt").read_text(encoding="utf-8").strip():
        raise ValueError("missing written conclusion")
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    try:
        verify(args.archive, args.results)
    except (ValueError, TypeError, OSError, KeyError) as exc:
        print(f"Rejected: {exc}", file=sys.stderr)
        sys.exit(1)
    print("Recomputed 300 rankings per field and checked all 600 outcome rows. Read report.txt before signing.")
