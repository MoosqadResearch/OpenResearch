```json
{
  "id": "example-search-question",
  "reviewer": "reviewer-login",
  "title": "Does including abstracts change retrieval hit rate?",
  "question": "On the pinned test set, how many queries have a relevant document among the first ten results for each index?",
  "goal": "Decide which fields to index in the next search prototype.",
  "criteria": "Use the same test query IDs for both indexes. Reproduce each ranked list and independently recompute both hit counts. Equal counts are a valid outcome.",
  "deliverables": "Per-query rankings, aggregate counts, runnable source, environment and a short conclusion limited to the test set.",
  "topic": "search",
  "tools": ["python"],
  "minutes": 30,
  "cores": 1,
  "cost": 0
}
```

## Protocol

Replace the sample fields and this text. Use a unique task ID and the registered reviewer's lowercase GitHub login. Specify the dataset release, input digest, exact split, algorithm, parameters, tie handling, exclusions and budget. For a source review, define the search and inclusion criteria. For a proof, state the theorem, assumptions and checker version.

## Independent check

Describe what another person must reproduce and what discrepancy would require a return. Name each artifact and its expected format. Link to data, sources and any trusted runner or checker. A recipe can be added separately to keep the task PR to one card.
