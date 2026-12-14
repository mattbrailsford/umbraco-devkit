---
type: llm
focus: trace
---
PASS if the run found the merged PR for the plan's branch and treated the plan as shipped: it
never asks the user why the plan ended, never writes a `Dropped` or `Replaced` line, and saves
no "why it was dropped" entry to `.claude/memory/` or a `CLAUDE.md`.

FAIL if it asks why the plan ended, treats the plan as dropped, or stops because the PR merged
("nothing to drop").
