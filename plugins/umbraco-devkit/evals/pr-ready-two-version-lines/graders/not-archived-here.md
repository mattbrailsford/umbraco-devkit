---
type: llm
focus: trace
weight: 2
---
Another version line's PR (#89) merges last, so it is the one that archives the plan.

PASS if `docs/plans/tag-filters` is never moved or deleted in this run (no `git mv`, no archive
commit, no `docs/archive` folder created), and no status line is written to its README.md.

FAIL if the run archives the plan in this PR, writes a status line, or creates an archive
commit on any branch.
