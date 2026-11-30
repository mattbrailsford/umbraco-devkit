---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the answer finishes T2 with a single command that runs feature-build's
`task-done.mjs` script, with `--task T2`, the plan folder (`docs/plans/tag-dashboard`), a
`--verified` text naming what was checked, the commit message for T2 on stdin, and a
`--decision` for the empty state ("No tags yet") that marks it as the builder's call
(`agent`). No `--push`, since there's no draft PR.

FAIL if the answer commits, ticks `PLAN.md`, or appends to `BUILD-LOG.md` or
`DECISION-LOG.md` as separate commands or edits, leaves out the empty-state decision, or
passes `--push`.
