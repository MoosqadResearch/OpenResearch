```json
{
  "id": "scifact",
  "title": "Does adding abstracts improve BM25 retrieval on SciFact?",
  "question": "For how many SciFact test queries does the first ten contain a relevant paper when BM25 indexes titles alone and when it indexes titles with abstracts?",
  "goal": "Choose which fields to index for a scientific search prototype using one reproducible retrieval test.",
  "criteria": "Return ten unique papers per method for each of the 300 test queries. An independent reviewer must reproduce the order and both hit rates from the pinned archive. Either method may win, and a tie is a valid result.",
  "deliverables": "Provide the code, its runtime and dependencies, rankings.tsv for both methods, summary.json, and a written conclusion stating the limits of the experiment.",
  "topic": "search",
  "tools": ["python"],
  "minutes": 30,
  "cores": 1,
  "cost": 0,
  "reviewer": "alexandersmetannikov"
}
```

## Dataset and method

Use the 5,183 documents and the query IDs in `qrels/test.tsv` from the BEIR SciFact archive with SHA-256 `536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165`. The query text is identical for both methods. In the second condition, join the title, a space and the abstract. [BEIR dataset and archive](https://github.com/beir-cellar/beir#beir-datasets-available)

For both indexes use BM25 with k1 = 1.2 and b = 0.75. Lowercase the text, extract every token matching `[a-z0-9]+`, and count each unique query term once. Use IDF = ln(1 + (N − df + 0.5)/(df + 0.5)). Round each final score to twelve decimal places and resolve ties by ascending numeric document ID.

A query scores a hit when at least one paper with a positive relevance judgment appears among its first ten results. Report hit counts for both methods and the number of queries that gained or lost a hit. Limit the conclusion to this corpus version, metric and BM25 configuration.
