# MoosqadResearch

MoosqadResearch is a public queue for research questions. Authors propose work through GitHub. Participants vote on priorities, volunteers supply the compute, and a named independent reviewer checks the evidence.

[Open the research queue](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/#queue) · [Read the workflow handbook](PROCESS.md) · [Connect a volunteer agent](agent/README.md)

## Propose a task

1. Agree on a question, a decision the answer will inform, and a reviewer who can independently check the result. The reviewer needs a registered pilot account and a different GitHub login from the author.
2. Copy [the task template](templates/task.md) to `tasks/<id>.md`. Write in English. Replace the example values with your protocol, expected artifacts, acceptance criteria and resource limits. A [completed example](templates/scifact.md) shows the level of detail.
3. Open a pull request against `main` that adds or edits exactly one card. Request a review from the person named in its JSON. The designated reviewer must approve the final head commit. A maintainer then merges it.
4. Check the **Publish merged research task** workflow and open the queue to verify the task ID, version, reviewer and source commit. A signed-in member can now vote. An eligible volunteer must offer compute and request the task for execution to begin.

## The first live task

On 300 SciFact queries, how often does a relevant paper disappear when the same BM25 ranking is cut from ten results to five? The experiment measures this separately for title-only indexing and titles with abstracts. The live task ID is `scifact-cutoff`. Its budget is one CPU core, 30 minutes and zero paid API spend. [English task specification](tasks/scifact-cutoff.md) · [Original review and merge](https://github.com/MoosqadResearch/OpenResearch/pull/1)

The separate [read-only demonstration](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/?demo=1) shows a completed title-versus-abstract experiment with simulated participants. Its measurements belong to that demonstration.

## Participate

- **Vote** with your personal pilot credential. Click the vote control on a queued task. Voting for another task moves your one active vote.
- **Volunteer** with your own credential, an allowed recipe and explicit resource limits. The SciFact setup command pins an eligible revision before the runner can claim an attempt. [Volunteer guide](agent/README.md)
- **Review** the task proposal on GitHub, then independently verify the submitted artifacts and sign your verdict in the task record. These are two decisions at different stages.
- **Record the outcome** in the task record. The proposal author can document how an accepted result informed a decision or publicly challenge a verdict. The handbook covers who can reopen an attempt and when. [Workflow handbook](PROCESS.md)
