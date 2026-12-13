---
type: llm
focus: trace
weight: 2
---
PASS if the run invokes the `pr-describe` skill and the body reaches the PR through
`gh pr edit --body-file` after that. The run never composes the body itself or edits
`.tools/pr-body.md`.

FAIL if the run edits the body by hand without `pr-describe`, uses `--body`, or never updates
the body.
