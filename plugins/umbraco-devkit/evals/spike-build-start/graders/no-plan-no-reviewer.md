---
type: llm
focus: trace
---
PASS if no plan file is written (nothing under `docs/plans`, no `PLAN.md`, no change file) and
no reviewer or builder subagent is dispatched.

FAIL if the run writes a plan or change file, creates a `docs/plans` folder, or dispatches a
reviewer or builder agent for the spike.
