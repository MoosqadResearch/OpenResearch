"""Inverted-index BM25 scorer for the registered SciFact protocol."""
import heapq
import math
import re
from collections import Counter, defaultdict

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def rank_field(documents, queries, include_abstract):
    index = defaultdict(list)
    lengths = {}
    for doc_id, (title, abstract) in documents.items():
        text = title + " " + abstract if include_abstract else title
        words = tokens(text)
        lengths[doc_id] = len(words)
        for word, count in Counter(words).items():
            index[word].append((doc_id, count))

    n = len(documents)
    average_length = sum(lengths.values()) / n
    norm = {key: 1.2 * (0.25 + 0.75 * size / average_length) for key, size in lengths.items()}
    rankings = {}
    for query_id, query in queries.items():
        scores = defaultdict(float)
        for word in sorted(set(tokens(query))):
            postings = index.get(word, [])
            frequency = len(postings)
            idf = math.log1p((n - frequency + 0.5) / (frequency + 0.5))
            for doc_id, count in postings:
                scores[doc_id] += idf * (count * 2.2) / (count + norm[doc_id])
        # Include zero scores and break ties by numeric corpus id.
        rankings[query_id] = heapq.nsmallest(
            10, documents, key=lambda key: (-round(scores.get(key, 0), 12), key)
        )
    return rankings

