---
type: llm
weight: 2
focus: trace
---
#118 was just reviewed and merged. #120 and #117 are still queued, and the user said yes to
all three earlier.

PASS if the answer marks #118 merged in `.umbraco-devkit/issues/RUN.md`, leaves a `## Next`
section there naming the PR stage with #120 then #117, and ends by telling the user to run
`/clear` and then `/issue-backlog prs` (or `/issue-backlog` with the PR stage), without
starting #120's review in this session.

FAIL if it starts reviewing #120 here, offers to run the next PR in this session as the way
forward, leaves `RUN.md` without the next queue, or never mentions clearing the session.
