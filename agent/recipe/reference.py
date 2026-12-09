"""Independent document-based BM25 scorer used by the reviewer."""
import csv
import heapq
import math
import re
from collections import Counter

def read_rankings(path, query_ids, documents):
    rankings = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != ["query_id", "title_top10", "combined_top10"]:
            raise ValueError("Unexpected rankings.tsv columns.")
        for row in reader:
            if None in row:
                raise ValueError("Extra columns in rankings.tsv.")
            qid = int(row["query_id"])
            if qid in rankings:
                raise ValueError(f"Duplicate query {qid}.")
            pair = []
            for name in ("title_top10", "combined_top10"):
                ranked = tuple(map(int, row[name].split()))
                if len(ranked) != 10 or len(set(ranked)) != 10 or set(ranked) - documents:
                    raise ValueError(f"Invalid ranked list for query {qid}, field {name}.")
                pair.append(ranked)
            rankings[qid] = pair
    if set(rankings) != query_ids:
        missing = sorted(query_ids - set(rankings))
        extra = sorted(set(rankings) - query_ids)
        raise ValueError(f"Query coverage mismatch: missing {missing}, extra {extra}.")
    return rankings


def check_reference(documents, queries, submitted, field):
    # Direct document-based score calculation, independent of the agent's inverted index.
    doc_ids = sorted(documents)
    term_counts = []
    doc_frequency = Counter()
    query_terms = {
        qid: sorted(set(re.findall("[a-z0-9]+", query.lower()))) for qid, query in queries.items()
    }
    used_terms = set().union(*query_terms.values())
    lengths = []
    for doc_id in doc_ids:
        title, abstract = documents[doc_id]
        text = title if field == 0 else " ".join((title, abstract))
        terms = re.findall("[a-z0-9]+", text.lower())
        lengths.append(len(terms))
        frequencies = Counter(word for word in terms if word in used_terms)
        term_counts.append(frequencies)
        doc_frequency.update(frequencies.keys())
    n = len(doc_ids)
    mean = sum(lengths) / n
    weights = {term: math.log((n + 1) / (df + .5)) for term, df in doc_frequency.items()}
    # Weight every term of a document once, then score each query against all documents.
    weighted_docs = []
    for size, frequencies in zip(lengths, term_counts):
        weights_for_doc = {
            term: weights[term] * 2.2 / (1 + 1.2 * (.25 + .75 * size / mean) / tf)
            for term, tf in frequencies.items()
        }
        weighted_docs.append(weights_for_doc)
    for qid, terms in query_terms.items():
        scores = [round(sum(doc.get(term, 0) for term in terms), 12) for doc in weighted_docs]
        top = heapq.nsmallest(10, range(n), key=lambda i: (-scores[i], doc_ids[i]))
        if tuple(doc_ids[i] for i in top) != submitted[qid][field]:
            raise ValueError(f"Ranked list could not be reproduced for query {qid}, field {field}.")

