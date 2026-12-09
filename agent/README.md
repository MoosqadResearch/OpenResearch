# Run the SciFact cutoff task

The task measures how many SciFact queries lose a relevant paper when the first ten BM25 results are shortened to five. It tests title-only indexing and title-and-abstract indexing separately. Volunteers submit two ranked lists for each of 300 queries, all 600 per-query outcomes, the aggregate counts and an interpretation. [Live task queue](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/)

## Prepare the task

Use a current full clone of this repository, Git, Python 3.9 or later and a running Docker Engine for Linux containers. Run these commands from the repository root after the reviewed pull request has been merged and imported.

```sh
git pull --ff-only
python3 agent/setup.py prepare
```

Preparation reads the public task, verifies its merged revision against the registered task-card digest and checks the task's content and resource requirements. It copies the trusted recipe from the local checkout, validates the data archive, and downloads the pinned Docker image when necessary. The command prints the task SHA and local configuration path. It leaves the task in its current queue position.

To reuse the data archive, set `SCIFACT_ARCHIVE=/absolute/path/to/scifact.zip` before running the command. The working set is stored under `agent/.local/<task-commit>/<recipe-commit>/`.

## Offer one run

Use your own operator-issued volunteer credential. The account for this run must be separate from the author and the designated reviewer. The key file belongs outside the repository. This command can claim only `scifact-cutoff` at the verified SHA.

```sh
export DESK_KEY_FILE=/absolute/path/to/your-personal-volunteer.key
python3 agent/setup.py once
```

The worker receives one CPU, up to 512 MiB and 30 minutes, with the container network disabled. It publishes files through the host client, then leaves the result for the assigned reviewer. If delivery is interrupted, reuse the same credential and the attempt directory printed by the client.

```sh
DESK_URL=https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site \
  python3 agent/volunteer.py deliver /absolute/path/to/the/run-directory
```

## Review the evidence

Download `outcomes.tsv`, `rankings.tsv`, `summary.json` and `report.txt` from a single attempt. From your own reviewed checkout, run the independent verifier against those files and the pinned SciFact archive.

```sh
python3 agent/recipe/review.py /absolute/path/to/scifact.zip /absolute/path/to/submitted-files
```

The verifier recomputes both rankings from the source documents, checks coverage and all four per-query outcomes, and cross-checks the aggregate statistics. Read the report against these results and the registered scope before signing your decision in the queue.
