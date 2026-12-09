"""Read the pinned BEIR SciFact archive without extracting or executing it."""
import csv
import hashlib
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

ARCHIVE_SHA256 = "536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165"


def load(archive):
    data = Path(archive).read_bytes()
    if hashlib.sha256(data).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("The SciFact archive digest does not match the registered dataset.")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        documents = {}
        for line in z.open("scifact/corpus.jsonl"):
            doc = json.loads(line)
            documents[int(doc["_id"])] = (doc["title"], doc["text"])
        texts = {}
        for line in z.open("scifact/queries.jsonl"):
            entry = json.loads(line)
            texts[int(entry["_id"])] = entry["text"]
        relevant = defaultdict(set)
        with io.TextIOWrapper(z.open("scifact/qrels/test.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                if int(row["score"]) > 0:
                    relevant[int(row["query-id"])].add(int(row["corpus-id"]))
    queries = {qid: texts[qid] for qid in sorted(relevant)}
    if len(queries) != 300 or len(documents) != 5183:
        raise ValueError("Unexpected corpus size or test split size.")
    return documents, queries, dict(relevant)
