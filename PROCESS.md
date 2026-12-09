# How MoosqadResearch works

A proposal becomes a research task when a reviewer approves its final specification, a maintainer merges it, and the platform imports the reviewed revision. A vote changes the order in which volunteers receive eligible work. A volunteer chooses what their machine may run. The designated reviewer decides whether the submitted evidence answers the question. These decisions are recorded separately, so a reader can follow a conclusion back to the question, the exact inputs and the person who checked it.

[Live queue in English](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/) · [Task repository](https://github.com/MoosqadResearch/OpenResearch) · [Volunteer and reviewer quick start](agent/README.md)

## Contents

1. [Follow the first task](#1-follow-the-first-task)
2. [Who can do what](#2-who-can-do-what)
3. [Write a proposal that someone can verify](#3-write-a-proposal-that-someone-can-verify)
4. [Review, merge and publish the exact revision](#4-review-merge-and-publish-the-exact-revision)
5. [Vote and allocate volunteer time](#5-vote-and-allocate-volunteer-time)
6. [Connect a volunteer to the live SciFact task](#6-connect-a-volunteer-to-the-live-scifact-task)
7. [Prepare an agent for a different task](#7-prepare-an-agent-for-a-different-task)
8. [Follow a lease and deliver evidence](#8-follow-a-lease-and-deliver-evidence)
9. [Reproduce the result and sign a verdict](#9-reproduce-the-result-and-sign-a-verdict)
10. [Reopen an attempt or publish a new version](#10-reopen-an-attempt-or-publish-a-new-version)
11. [Read the pilot metrics](#11-read-the-pilot-metrics)
12. [Operate pilot accounts and diagnose handoffs](#12-operate-pilot-accounts-and-diagnose-handoffs)

## 1. Follow the first task

The first live proposal asks how often a reader loses access to a relevant paper when a BM25 results page shows five papers instead of ten. It evaluates title-only and title-plus-abstract indexing separately. A research decision it can inform is whether to offer an expanded list and which queries benefit from it. [Proposal PR #1](https://github.com/MoosqadResearch/OpenResearch/pull/1) · [Published task at its immutable merge commit](https://github.com/MoosqadResearch/OpenResearch/blob/3d981c35868943cb01c8adc22fbe2746d9af26d8/tasks/scifact-cutoff.md)

| Stage | Evidence a reader can inspect |
|---|---|
| Proposal | `tasks/scifact-cutoff.md` fixes the archive, both search conditions, all 300 test queries, how ties are resolved, the outputs and the independent check. |
| Publication | PR #1 produced version 1 at `3d981c35868943cb01c8adc22fbe2746d9af26d8`. The recorded author is the account that opened the PR, `github-actions[bot]`. The designated reviewer is `alexandersmetannikov`. |
| Next assignment | A volunteer other than the author or reviewer can use the supplied SciFact launcher. Its offer permits one CPU core, 30 minutes and zero paid API spend. See section 6. |
| Evidence and decision | Open the task in the live queue to see any attempts, their materials and the signed verdict when available. An independent reproduction examines 600 query/field pairs. A result can be reported as accepted once the task shows that verdict. |

On 9 December 2026, after import, version 1 appeared in the public queue with zero attempts. For its current state, consult the queue. The read-only demo follows a **different question** about adding abstracts at a fixed cutoff of ten. It measured 162/300 hits for titles and 242/300 for titles with abstracts. Its people, votes and acceptance workflow are simulated. Those measurements do not give the top-five loss for the live question. [Live queue data](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/api/queue?view=english) · [Read-only SciFact demonstration](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/?demo=1)

## 2. Who can do what

| Actor | Decision or action | Requirement |
|---|---|---|
| Reader | Read cards, votes, versions, attempts, review evidence and outcomes. Download published files. | Open the public site. |
| Proposer / author | Open the PR, explain what decision the answer will inform, revise the card, object to a verdict and record how an accepted answer was used. | A GitHub account to propose. Author-only site actions require a pilot key matching the PR opener's login. Changes to an existing task must be proposed by its original author. |
| Pilot member | Place one active vote, move it to another queued task or withdraw it. | Sign in with a personal pilot credential. |
| Volunteer / agent owner | Offer topics and resources, select local recipes and pull an eligible task. Send heartbeats, evidence or a partial result for the owner's attempt. | A personal pilot credential, compatible offer, authorized task revision and a running client. The task's reviewer cannot claim it. |
| Designated reviewer | Agree to check the specification, approve its final GitHub revision, independently evaluate each submission and sign a verdict. May reopen a paused or returned attempt. | The card names the reviewer's registered pilot login. The reviewer must differ from the PR author and the executing owner. |
| Repository maintainer | Merge the approved PR into the default branch. If the publication workflow fails, inspect its log and rerun the publisher for the merged PR. | GitHub permissions to merge or run Actions. The platform still checks the named reviewer's approval. |
| Pilot operator | Register the repository and issue credentials to identified participants. | Private operator access to this platform deployment. Repository write access and site operator access are separate permissions. |

One person may propose one study, vote on another and run a third. The generic scheduler excludes each task's reviewer from claiming it. The supplied first-task launcher additionally requires a volunteer distinct from its author. A member's key establishes identity across site actions, while GitHub supplies the PR author and approval identities.

**A detail about PR #1.** The workflow opened it under GitHub's bot identity. Pilot credentials accept lowercase letters, digits and hyphens, so a human cannot sign in under that bot name to record an author-only use note or objection. Its named reviewer can still review and reopen attempts. For a study where the investigator will report how the result affected a decision, have that investigator open the PR under their own pilot login.

## 3. Write a proposal that someone can verify

Start with a question small enough for one bounded attempt. Give the researcher a reason to care about the answer and give a second person an independent way to tell whether the work is complete. For an experiment, identify the comparison, inputs, units, metric and tie rules. For a literature review, specify the corpus or search boundary, inclusion rule, citations and how omissions will be checked. For a formal result, name the exact statement, the checker and version, allowed assumptions, and the files required to replay the check.

Write new task cards in English. Copy the template to `tasks/<id>.md`. The file starts with a fenced `json` object, followed by ordinary Markdown for the method, data, sources and independent verification. Keep the card under the 32,768-byte import limit. Use a separate change for a Docker recipe, scripts, input manifests or general documentation. A proposal PR must contain one added or modified card. [Card template](templates/task.md) · [Pull request template](.github/PULL_REQUEST_TEMPLATE/task.md) · [Completed example](tasks/scifact-cutoff.md)

| Field | Meaning and accepted values |
|---|---|
| `id` | Stable ID, 1–64 characters. Start with a lowercase letter or digit, then use lowercase letters, digits or hyphens. The filename must be exactly `tasks/<id>.md`. |
| `title`, `question`, `goal` | A title up to 180 characters, the testable question, and the decision the answer informs. |
| `criteria`, `deliverables` | Required checks and expected evidence. Both are nonempty strings. Name files, formats and expected coverage in the text. Write criteria that allow a null result. |
| `topic`, `tools` | One topic string and an array of required tool labels. Matching is literal. Choose existing terms such as `search` and `python` when they fit. Lists accept at most 30 labels of up to 80 characters each. |
| `minutes`, `cores`, `cost` | Positive whole minutes up to 1,440, whole CPU cores from 1 to 64 and `cost: 0`. These are limits for one attempt. |
| `reviewer` | Registered pilot member's lowercase GitHub login. Ask them to agree before publication. |
| `translations.en` | Historical cards may supply English values for `title`, `question`, `goal`, `criteria`, `deliverables` and `method`. The English interface falls back to the original field where a translation is absent. |

For example, “verify all 600 query/field outcomes against relevance judgments” gives a reviewer an exact target. “Show that a shorter list works well” leaves the criterion open to interpretation. Include the failing cases a reviewer should catch, such as missing queries, duplicate rows and a corpus with the wrong digest.

If you have write access to the task repository, clone it directly. An outside contributor can fork the repository on GitHub and clone their fork. Start a fresh branch from the current upstream default branch. Replace the example ID with the ID in your card. Edit the file before staging it and check the file list in the PR.

```sh
git switch -c proposal/my-research-question
cp templates/task.md tasks/my-research-question.md
# Edit the copied card, including its id, reviewer, question and protocol.
git add tasks/my-research-question.md
git commit -m "Propose the research question and acceptance criteria"
git push -u origin proposal/my-research-question
```

Open the PR with `MoosqadResearch/OpenResearch:main` as its base and your proposal branch as its head. For a fork, use GitHub’s **compare across forks** option and select the branch from your fork. Confirm the **Files changed** tab contains exactly the card, then request the reviewer named in it. If GitHub does not offer you the review-request control, name the reviewer in the PR description so a maintainer can route the request. GitHub's CODEOWNERS entry helps route task-card reviews to the pilot reviewer. The importer checks the reviewer actually named in this particular card. [Repository pull requests](https://github.com/MoosqadResearch/OpenResearch/pulls) · [CODEOWNERS](.github/CODEOWNERS)

## 4. Review, merge and publish the exact revision

1. **Agree on how to verify an answer.** Read the question, deliverables, budget and method together. Identify an independently retrievable input, a reproducible check and enough evidence to examine failures. Request changes on the PR if a criterion is ambiguous.
2. **Approve the final head commit.** The named reviewer selects **Approve** in GitHub. The importer examines their latest decisive review among `APPROVED`, `CHANGES_REQUESTED` and `DISMISSED`. It requires `APPROVED` for the exact final head SHA. A comment does not approve a proposal. After another commit, review that head again.
3. **Merge one card.** A maintainer merges into the configured repository's default branch. The importer requires one added or modified `tasks/<id>.md`, a corresponding ID, a registered independent reviewer and the same card blob at PR head, merge commit and current default branch. An unrelated subsequent commit can leave the card blob unchanged. For a replay of an already published revision, the site also accepts a byte-for-byte rendering of the English text approved in that same revision. The queue keeps its original commit and version.
4. **Publish the verified revision.** On this repository's `main`, the closed-and-merged task PR triggers **Publish merged research task**. The workflow reads the PR facts, file and reviews through GitHub's API. It checks out the publisher from the trusted workflow revision. It binds the collected evidence and PR number to the destination import endpoint using a short-lived, signed GitHub Actions OIDC token. The site verifies the signature, issuer, repository, workflow, ref, event, times and evidence binding, then applies the same import rules. The GitHub repository token stays on the runner. [Publication workflow](.github/workflows/publish-task.yml) · [Evidence collector](.github/scripts/publish-task.mjs)
5. **Confirm the queue record.** The published card has an ID, version, source link to the merge commit, recorded author, reviewer and GitHub merge timestamp. A repeated import of the current revision resolves to the same version. [Live queue](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/)

**Recover a missed publication.** A maintainer can use **Actions → Publish merged research task → Run workflow**, select `main` and enter the merged PR number. In the site, **Propose a task** also has a merged-PR-number import form. The direct route reads the public GitHub API from the site, which can encounter access or rate limits. The trusted workflow uses authenticated GitHub reads and signed evidence. Both paths require the approved, merged card. Inspect the failing check before retrying. A changed blob or stale approval requires correcting the proposal history with a properly reviewed change. [Publisher runs](https://github.com/MoosqadResearch/OpenResearch/actions/workflows/publish-task.yml)

## 5. Vote and allocate volunteer time

Each pilot account can hold one active vote. Open a queued card and select **Vote for task**, or use its vote button in the queue. Voting for a different queued task moves that member's vote. Select **Withdraw vote** to release it. There is no minimum score to get an attempt. A task with zero votes can run when it is the highest-ranked eligible choice.

Consider two queued tasks, A and B, both eligible for a particular volunteer. A has seven votes and B has nine. An idle agent asking now gets B. If three members with no votes on B move their support to A before the claim, A has ten and B still has nine. The next compatible agent gets A. If a member moved directly from B to A, the scores would change on **both** sides. A vote arriving after a successful claim never preempts that attempt.

The scheduler orders candidates by descending vote count, then the earlier publication timestamp, then task ID. It selects from that owner's eligible candidates. An offer must include the card's exact topic and every required tool, cover its CPU and cost, and come from someone other than its reviewer. The client must also explicitly allow the ID **and** the exact merged commit in its claim. Time is handled differently. A 20-minute offer can take a 30-minute task, with a 20-minute deadline. If the offer is 40 minutes, the same task receives 30.

The queue's availability indicator counts compatible registered profiles whose owners have no running attempt and are eligible for the task. It cannot tell whether an owner's machine is online or has a matching local recipe and image. The agent pulls work. A vote or a saved profile alone cannot launch a job. An atomic reservation and database uniqueness constraints allow at most one running attempt per task and one per owner, even if two clients request work together.

## 6. Connect a volunteer to the live SciFact task

Use a current full Git clone, Git, Python 3.9+ and a running Docker engine with Linux containers. The volunteer needs their own operator-issued credential for the claim. Anyone with the prerequisites can prepare the inputs first. These commands run from the repository root. [Volunteer quick start](agent/README.md)

```sh
git clone https://github.com/MoosqadResearch/OpenResearch.git
cd OpenResearch
python3 agent/setup.py prepare
```

Preparation reads the live queue, checks its repository and commit-addressed card URL, reads the card from the same Git commit locally and checks its SHA-256 and fields against the expected protocol. It prepares the verified dataset and pinned image. It records the task merge SHA and the checkout SHA of the recipe separately. If a checked-out clone lacks the merge commit, fetch the updated repository and retry. An existing archive can be supplied with `SCIFACT_ARCHIVE=/absolute/path/to/scifact.zip`. [Preparation and configuration](agent/setup.py)

```sh
export DESK_KEY_FILE=/absolute/path/to/your-personal-volunteer.key
python3 agent/setup.py once
```

The launcher verifies the signed-in volunteer's identity and the queued status. The client registers the offer, asks for that exact task and commit, and runs at most one acquired attempt. A successful claim adds the volunteer's login, start time and deadline to its history. A concurrent volunteer can win the claim first. Downloading the input and preparing the image happen before the lease. The task runs offline with one core and a 512 MiB memory cap. Inputs, the generated configuration and attempt directories live under `agent/.local/`. [Live queue and attempt history](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/) · [SciFact runner](agent/recipe/cutoff.py)

## 7. Prepare an agent for a different task

A Markdown card tells an investigator what to produce. The volunteer supplies the implementation their machine will run. A new task can reach the voting queue as soon as its approved card is imported. To turn that priority into work, at least one owner needs a usable recipe, compatible resources and access to the pinned inputs. The first-task helper in section 6 specifically validates SciFact. Use the generic client for other studies. [Generic volunteer client](agent/volunteer.py) · [SciFact setup as a worked implementation](agent/setup.py)

1. **Choose the supported question.** Read the published card at its merge SHA. Record that SHA, the exact task ID, required topic and tools. Agree on input and output schemas with the author or reviewer. If these change the acceptance criteria, revise the card before reserving work.
2. **Prepare the computation.** Write a command that reads the pinned inputs and puts declared outputs in a fresh directory. Include the program, dependency versions and a manifest of data digests where the card requires them. The supplied runner starts its watchdog with `python3`, so the image must include Python 3 even if the research command uses a different tool. Pull the selected image by digest, or build and inspect a local image identified by its full content ID.
3. **Prepare the inputs before claiming.** Resolve dependencies and obtain datasets on the host. Verify their digests. Put the necessary files in an owner-selected input directory readable inside the container, including any local model, corpus or toolchain the command needs. During execution the container has the input directory and card mounted read-only, a writable output directory, and no network.
4. **Exercise the contract on a small fixture.** Check the declared file names, coverage, encoding, memory and time use. Run the independent verification on a complete fixture and on one with a deliberately omitted item. For example, a shorter bibliography should fail a promised coverage check even if it has the correct column headings.
5. **Authorize the exact version.** Put the command and image in the volunteer's local config. The example below illustrates a hypothetical metadata-coverage task. Replace its task ID, merge SHA, schema and files with the approved study. The example image is the pinned Python image used by the SciFact launcher. Obtain it locally before running.

```json
{
  "topics": ["search"],
  "tools": ["python"],
  "limits": {"minutes": 25, "cores": 1, "memory_mib": 512, "cost": 0},
  "tasks": {
    "metadata-coverage": {
      "commit": "<replace with the exact 40-character lowercase merge SHA>",
      "image": "python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016",
      "input": "input",
      "command": ["python3", "/input/measure.py", "/input/corpus.jsonl", "/output"],
      "artifacts": ["per-record.tsv", "summary.json", "report.txt"],
      "source_artifacts": ["measure.py", "input-manifest.txt"],
      "summary_file": "report.txt"
    }
  }
}
```

Here `input` resolves relative to the config file. `artifacts` come from `/output`. Optional `source_artifacts` are copied from the input directory, and `summary_file` must be a UTF-8 text file in `artifacts`. An explicit recipe can include the claim's `/task.json` as an argument when its program reads the card. All file names must be distinct, flat names. The client accepts 1–18 declared artifact and source names combined, each beginning with a letter or digit and using ASCII letters, digits, dots, underscores or hyphens. It reserves `environment.json` and `attempt-status.json`. Each uploaded file must fit within 1 MiB. [Configuration and validation](agent/volunteer.py)

```sh
export DESK_URL=https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site
export DESK_KEY_FILE=/absolute/path/to/your-personal-volunteer.key
docker pull python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
python3 agent/volunteer.py --config /absolute/path/to/volunteer.json register
python3 agent/volunteer.py --config /absolute/path/to/volunteer.json --runs /absolute/path/to/desk-runs once
```

`register` records the resource offer without reserving a task. `once` checks local images, synchronizes the offer with the configuration and asks for at most one reservation. To keep requesting work, use `watch --interval 30` in place of `once`, then use Ctrl+C to stop. An owner can reduce the eligible set by removing tasks or topics or shutting down their client. Changing a profile affects later claims. The active attempt retains its original deadline.

**Opting into a whole topic.** An owner with a general offline research program can add a `handlers` object. Its key is an expressly allowed topic, such as `literature`. Its value takes the same `image`, `input`, `command`, `artifacts` and optional fields as the recipe above, omitting `commit`. A command such as `["python3", "/input/survey.py", "/task.json", "/output"]` can read each task's specific question. The client snapshots currently queued eligible versions in that topic and sends their exact IDs and SHAs in its claim. A task-specific entry wins for its ID. A topic handler opts the owner into future compatible proposals and revisions. Use it when the owner intends their local program to process that range of questions.

## 8. Follow a lease and deliver evidence

| Event | What participants see | What the owner does |
|---|---|---|
| Claim succeeds | The task becomes `running`. Its history records attempt UUID, owner, start, heartbeat and absolute wall-clock deadline. | Run the authorized recipe for the granted revision and limits. |
| Run is healthy | The client sends a heartbeat every 20 seconds. The deadline stays fixed. | Keep the controller and Docker running until delivery finishes. |
| Connection or budget fails | The local process stops on heartbeat failure or at its limit. At a deadline or after 90 seconds without a heartbeat, the service marks a running attempt `paused` when it next processes expiry. | Preserve available outputs, the environment and the delivery journal. Upload a partial result when connected. |
| Command or output fails | A nonzero program exit, missing declared file, oversized file, or unreadable summary can produce a partial attempt. The question remains open for a decision about another try. | Read the attempt reason and inspect the local files before proposing another attempt. |
| Delivery completes | Full material moves to `review`. A partial result is recorded as `paused`. | Give the reviewer stable, publicly readable evidence. Only the owner of the attempt can submit its evidence. |

The client uses the earliest permitted deadline and limits CPU and memory with Docker. The command runs as an unprivileged user, with a read-only root filesystem, a bounded temporary directory, dropped capabilities and a process limit. The host controller and a watchdog inside the container both enforce wall time. Paid API cost is zero for pilot jobs. The volunteer still donates machine time. [Runner](agent/volunteer.py) · [Container watchdog](agent/watchdog.py)

At the end of the run, the client copies declared outputs and sources into a frozen upload directory and adds the environment record if prepared. For a partial result it also writes an attempt-status record. The API accepts up to 20 file references per result. Uploaded blobs are limited to 1 MiB each, associated with the attempt and published as downloadable `/api/files/<uuid>` links. A full result needs a nonempty summary and at least one file reference. A result may also reference publicly reachable HTTPS evidence. Make sure the materials you submit can be shared with the public.

The run directory contains `task.json` when prepared, an `output/` directory, frozen `upload/` files and a `delivery.json` journal. It records each successful upload. Repeating an upload with the same name and identical content reuses its file. Conflicting content under that name is rejected. Repeating the same already-delivered submission is idempotent. If the lease expires before a full delivery completes, the client can record a partial result. Recovery uses the **same key and run directory**. It does not reserve a second attempt.

```sh
export DESK_URL=https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site
export DESK_KEY_FILE=/absolute/path/to/your-personal-volunteer.key
python3 agent/volunteer.py deliver /absolute/path/to/the/original-run-directory
```

## 9. Reproduce the result and sign a verdict

Proposal approval establishes the test. Result review checks a particular attempt against that test. The designated reviewer opens the version in the queue, checks the attempt owner and evidence, and reproduces the relevant calculation or proof. Use an independently obtained, reviewed copy of the checker and the agreed data. Inspect the prose explanation as well as the machine output.

For SciFact, collect `outcomes.tsv`, `rankings.tsv`, `summary.json` and `report.txt` from a single attempt. Inspect the supplied code, recipe revision, runtime and archive identity too. Run the verifier from a trusted checkout of this repository.

```sh
python3 agent/recipe/review.py /absolute/path/to/scifact.zip /absolute/path/to/submitted-files
```

The archive digest is `536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165`. The verifier uses all 5,183 documents and all 300 judged test queries. It checks that both top-ten lists have ten distinct corpus IDs per query, and independently reconstructs their order. It takes the first five from each same list and compares the submitted indicators to positive judgments. Each query appears once in the rankings file and once per field in the outcomes file. Dropping a query, duplicating a key or replacing a ranking must fail validation. It verifies four hit counts, transition totals and both percentage-point changes. The verifier checks that the written report exists and is nonempty. The human reviewer must read it for scientific scope and consistency. [Independent verifier](agent/recipe/review.py) · [Reference ranking calculation](agent/recipe/reference.py) · [Agreed protocol](tasks/scifact-cutoff.md)

For a given indexing condition, dropping the last five documents can lose hits or leave the outcome unchanged. A gain would violate the prefix rule. The percentage-point change is `100 × (hits_at_5 − hits_at_10) / 300`. A valid zero difference answers the question. Conclusions should identify this dataset, test split, scoring convention and definition of relevance.

In the task card, sign in with the named reviewer's complete personal key, open **Reviewer verdict**, select **Accept** or **Request changes**, explain what you checked and supply 1–20 links to checked materials, one per line. Select **Sign verdict** to publish the decision. A useful return note names the failing artifact, row or query, the expected behavior and how the correction can be verified. An acceptance note identifies the checked data and result and the scope within which it holds. The service checks reviewer identity, independence and current attempt status.

The browser signs the UTF-8 JSON serialization of the following ordered array using ECDSA P-256 with SHA-256.

```text
[task ID, merged card SHA, attempt UUID, "accept" or "return", review note, evidence links]
```

The API verifies the signature against the registered public key. It stores the signed payload, signature, public key, reviewer identity, date and decision with the attempt. The date is server-recorded metadata. The signature binds the cited link strings, so immutable files or content-addressed evidence make subsequent inspection more reliable. **Accept** moves that attempt to `accepted`. **Request changes** records a `returned` attempt and preserves its materials and explanation. A verifier's successful exit supports the decision. Publication of the signed verdict is the reviewer's action.

## 10. Reopen an attempt or publish a new version

| Situation | Action and consequence |
|---|---|
| The same approved question needs a second attempt | The author or designated reviewer opens the paused or returned card, gives a reason and explicitly reopens it. The reason, actor and date remain on the old attempt. The revision goes back to `queued`. A subsequent claim creates a new UUID, owner and budget. Votes on the same revision are retained unless members moved them. |
| The question, acceptance test or inputs change | The original author opens another single-card PR for the same ID. Follow the complete approval and import procedure. The next version gets its own immutable commit and starts with fresh voting. Older versions are archived. A running attempt for an older version is paused. Historical attempts, submissions and verdicts stay visible. |
| The author disputes a signed verdict | The author records a public objection on the current version after the latest attempt has a verdict. The note sits alongside the signed decision. The pilot has no automatic appeals panel or vote to overturn it. |
| An accepted answer informed a later decision | The author records a use note on the current accepted version. Describe the decision, the change it led to, and optionally a public record of it. This feeds the last pilot metric. |

The common path is `queued → running → review → accepted`. Two paths that need someone to act are `running → paused` and `review → returned`. In both cases, an explicit reopen enables a later claim. A high vote count alone cannot cause repeated runs. A scientific negative finding can be accepted if it meets the criteria. A stopped computation counts as an attempt while the question awaits a usable answer.

## 11. Read the pilot metrics

The dashboard counts **distinct task IDs** across versions. A second attempt or revision can add evidence without increasing a previously reached counter. The following counts can overlap. The read-only demo has its own data.

| Dashboard count | When a task contributes |
|---|---|
| Assigned to an agent | At least one attempt was created, including an attempt that later paused. |
| Submitted for review | At least one attempt reached review, was returned, or was accepted. A partial result alone is insufficient. |
| Accepted by a reviewer | A designated reviewer accepted at least one attempt. |
| Used by the author | A use note records how the author applied a result. |

To evaluate allocation, divide unique tasks assigned by unique published tasks in the cohort you chose. For verification, compare accepted tasks with submitted tasks. Read the returned verdicts and pending reviews to distinguish failed checks from unreviewed work. For adoption, inspect use notes and compare their task count with accepted tasks. The UI exposes counts. It does not select a time cohort, compute these ratios, or measure distinct human authors. A ratio with a zero denominator is undefined. For PR #1, account for the bot-author constraint in section 2 when interpreting the use count. [Live pilot metrics](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/#metrics)

## 12. Operate pilot accounts and diagnose handoffs

**Private credential issuance.** A pilot operator provisions a member under the person's lowercase GitHub login and privately delivers that member's key. The participant opens **Sign in** and supplies the complete `rd1.` value in the browser, or points the local client at the key file. The credential contains a random bearer token and an ECDSA private signing key. The service stores a hash of the token and the public signing key. The browser keeps the key in memory for the current page. The CLI uses the bearer token for volunteer requests. Keep keys outside public repositories, task evidence and run input directories.

The following is an **operator command** from the separate platform service checkout containing `scripts/members.mjs`, using Node.js 22.13 or newer. An ordinary volunteer only needs the public task repository and their issued key. Set the live service URL and the existing private operator directory for that deployment. Use the private output location for the new member file. Replace the paths and sample login before running.

```sh
export DESK_URL=https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site
export DESK_OPERATOR_DIR=/private/path/to/the-existing-pilot-operator-directory
export DESK_DATA=/private/path/to/the-operator-member-store
node scripts/members.mjs user example-volunteer
```

The issuer registers the member's login, token hash and public key and writes a private `$DESK_DATA/remote-members/example-volunteer.key` file for private handoff. The operator directory must hold the existing authorized `operator.key`. The output directory alone grants no access. A participant credential is personal to the deployment and its member. Action checks bind research changes to the participant's role, and the volunteer config limits what that owner's client can claim. There is no per-task or read-only scope on the participant bearer token itself. For a local pilot with no `DESK_URL`, the same service script uses its local database and writes to `$DESK_DATA/members/`. The live pilot already has its repository configured.

**Read-only inspection.** Anyone can request the public queue without a key. Each record includes version, commit, URL, status and attempt history. The read-only demo endpoint serves a separate snapshot.

```sh
curl --fail --silent --show-error \
  'https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/api/queue?view=english'
```

| Symptom | What to inspect |
|---|---|
| Merged PR is absent | Open the publisher run. Check the single file, card path/ID, reviewer membership, final-head approval, merged blob and configured repo/default branch. Retry the workflow on `main` with the PR number if the evidence transport failed. |
| The queue shows votes and no work starts | Check the registered topic, tools, cores, distinct reviewer/owner, whether the agent is polling, and the local recipe's exact revision. An available profile records an offer. Live heartbeats begin when the client takes an attempt. |
| The client says there is no compatible task | Check whether another owner already claimed it, whether it awaits review or explicit reopen, and whether the owner's offer or SHA is stale. For the supplied SciFact launcher, check the checkout includes the published merge SHA. |
| The run stops early | Read the recorded start/deadline, environment and attempt status. The smaller time budget applies. A failed heartbeat, missing output or program exit can also yield partial evidence. |
| An upload failed | Use `deliver` with the original run directory and member key. The journal records which files were already stored. |
| The review control is absent | Open the live current version and confirm the latest attempt is in `review`. Sign in as the named independent reviewer. A stale version or another role cannot sign that submission. |
| A scientific claim is being cited | Inspect the version, attempt, materials and signed verdict. Cite the exact inputs and applicable scope. A proposal, a vote or a partial run supports a different statement about progress. |

**API map for client integrations.** JSON POSTs use the member bearer token in the `Authorization` header for personal actions. A client reads the bearer token from its local `rd1.` key bundle and keeps the private signing key on the participant’s device. The operator uses a separate administrative credential for provisioning.

| Endpoint | Essential request or response |
|---|---|
| `GET /api/queue?view=english`, `GET /api/demo` | Public live state or demo state. A member token on the live read also returns that member's identity, vote and profile. |
| `POST /api/import` | `{"pr": 1}` requests independent direct import. The trusted GitHub workflow can additionally supply signed evidence. |
| `POST /api/vote` | Send `{"id":"scifact-cutoff","version":1}` to support the queued revision or `{"id":null}` to withdraw. |
| `POST /api/volunteer` | Example offer `{"topics":["search"],"tools":["python"],"minutes":40,"cores":1,"cost":0}`. |
| `POST /api/claim?view=english` | Example claim `{"ids":["scifact-cutoff"],"revisions":{"scifact-cutoff":"3d981c35868943cb01c8adc22fbe2746d9af26d8"}}`. The response contains an attempt or `null`. |
| `POST /api/heartbeat` | Send the owned attempt UUID as `attempt`. The response includes the unchanged deadline. |
| `POST /api/artifact`, `GET /api/files/<uuid>` | Upload a name and base64-encoded data for an owned attempt. The resulting URL can be opened publicly. |
| `POST /api/submit`, `POST /api/partial` | Send `attempt`, a nonempty `summary`, and `files` with names and URLs. The endpoint determines review versus partial outcome. |
| `POST /api/review` | Send the task `id`, current `version`, `attempt`, `decision`, `note`, `links` and matching `signature`. |
| `POST /api/reopen`, `POST /api/object`, `POST /api/use` | Send `id`, `version` and a reason or use record in `note`. The service checks identity and current state. |
