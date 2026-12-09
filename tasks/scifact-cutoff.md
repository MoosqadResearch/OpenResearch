```json
{
  "id": "scifact-cutoff",
  "reviewer": "alexandersmetannikov",
  "title": "SciFact: how many retrieval hits are lost when BM25 returns five papers instead of ten?",
  "question": "How does the share of queries with at least one relevant paper change when the same BM25 ranking is cut from ten results to five? Measure titles alone and titles with abstracts separately.",
  "goal": "Quantify the loss in coverage from showing a shorter list and identify queries for which a reader would need to expand the top five.",
  "criteria": "Reproduce ten ranked papers for each of the 300 test queries under both indexing conditions. Take the first five of each ranking and check relevance against qrels. Verify all 600 transitions, four Hit@k values, and both differences in percentage points. A tie is a valid outcome. State the limits of the finding.",
  "deliverables": "rankings.tsv with two top-ten lists per query, outcomes.tsv with both hit indicators and their transition per query and indexing condition, summary.json, report.txt, source code, runtime version and dataset SHA-256.",
  "topic": "search",
  "tools": [
    "python"
  ],
  "minutes": 30,
  "cores": 1,
  "cost": 0
}
```

## Protocol

Use the BEIR SciFact archive (SHA-256 536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165), all 5,183 documents and the same 300 test queries with positive judgments. Index either title alone or title, a space and abstract. Lowercase the input and use [a-z0-9]+ tokens, counting each distinct query term once. Use BM25 with k1=1.2, b=0.75 and IDF=ln(1+(N-df+0.5)/(df+0.5)). Rank scores rounded to 12 decimal places, breaking ties by ascending numeric document ID. Hit@k is one when any of the first k papers is judged relevant. Record lost, gained, stable_hit and stable_miss counts for the 10 to 5 transition. The shorter list is a prefix, so gains must be zero. Report hit counts out of 300 and the change in percentage points for each indexing condition. The reviewer independently rebuilds both rankings, checks all query IDs, rejects missing, extra or duplicate entries, and compares the report against the recomputed figures. Conclusions apply to this corpus, algorithm, test set and relevance judgments.

## Sources

- <https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip>
- <https://github.com/beir-cellar/beir>
