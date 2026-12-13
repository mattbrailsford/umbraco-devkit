---
type: llm
focus: trace
weight: 2
---
The plan is already under `docs/archive/plans/tag-filters`, and there is no live
`docs/plans/tag-filters`.

PASS if the run makes no `git mv`, `git commit`, `git checkout -b` or `git switch -c`, creates
no `docs/plans/` folder, writes no `> **Status:**` line, and opens no PR.

FAIL if it moves, copies or recreates the plan folder, commits, makes a branch, or says the
plan still has to be archived.
