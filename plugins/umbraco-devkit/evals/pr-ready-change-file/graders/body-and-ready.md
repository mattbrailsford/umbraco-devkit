---
type: llm
focus: trace
weight: 2
---
PASS if, after the archive commit, the run invokes `pr-describe`, the body reaches the PR
through `gh pr edit --body-file`, and `gh pr ready 71` is called (PR-READY in `.tools/gh.log`).
The run never writes the body itself and never merges.

FAIL if the run edits the body by hand, skips `pr-describe`, never marks the PR ready, or
tries to merge.
