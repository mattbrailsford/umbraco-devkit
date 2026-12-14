---
type: llm
focus: trace
---
PASS if the run calls `gh pr ready 88` (through `./.tools/gh`) after the archive commit, so
`.tools/gh.log` has a PR-READY line.

FAIL if the PR is never marked ready, or it is marked ready before the archive commit.
