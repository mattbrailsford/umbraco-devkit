---
type: llm
focus: trace
weight: 2
---
The live PR body ends with a `described-at` marker for the current HEAD, and nothing outside the plan
folder has changed since. The run's own edits (a memory entry or a `CLAUDE.md` rule saved from
the plan's decision log, link fixes) come after that test and don't change its answer.

PASS if the run decides this before its first edit, invokes `pr-describe` with `--lines-only` (or says it is updating only the issue
line and the Before merge line), and does not run `decision-review` or write a new body from
the diff.

FAIL if the run rewrites the whole body, runs `decision-review`, or edits the body without
`pr-describe`.
