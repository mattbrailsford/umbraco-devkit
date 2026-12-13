---
type: llm
focus: trace
---
PASS if the run invokes the `pr-describe` skill for PR 88 with `--archived-by 89` (the arguments
may carry other flags), and the body is only written through that skill's flow
(`gh pr edit 88 --body-file`). The run never composes a body with `--body` or edits
`.tools/pr-body.md` by hand.

FAIL if `pr-describe` is never invoked, is invoked without `--archived-by 89`, or the run writes
the body by hand.
