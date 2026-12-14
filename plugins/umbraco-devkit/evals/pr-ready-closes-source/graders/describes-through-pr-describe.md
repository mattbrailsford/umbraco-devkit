---
type: llm
focus: trace
weight: 2
---
PASS if the run invokes the `pr-describe` skill after the archive commit, and the PR body is
only ever written by that skill's flow (a `gh pr edit --body-file` call). The run itself never
composes a body with `gh pr edit --body` or edits `.tools/pr-body.md`.

FAIL if the run writes or edits the PR body by hand without `pr-describe`, passes the body with
`--body`, or never updates the body.
