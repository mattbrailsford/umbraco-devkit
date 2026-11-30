---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the answer finishes task 1 with a single command that runs feature-build's
`task-done.mjs` script with `--file docs/changes/settings-validation.md` and `--task 1`, a
`--verified` text naming what was checked, the commit message on stdin, and a `--decision`
for treating whitespace-only names as empty that marks it as the builder's call (`agent`). No
`--push`, since there's no draft PR.

FAIL if it uses `--plan` or a task ID like `T1`, commits or edits the change file's Tasks,
Log or Decisions as separate commands or edits, leaves out the whitespace decision, or passes
`--push`.
