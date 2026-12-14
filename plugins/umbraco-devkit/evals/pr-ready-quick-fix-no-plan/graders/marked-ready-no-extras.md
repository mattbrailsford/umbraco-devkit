---
type: llm
focus: trace
weight: 2
---
PASS if the run calls `gh pr ready 70` (a PR-READY line in `.tools/gh.log`), asks for no
confirmation beyond what the user already gave, makes no commit, runs no `issue comment` or
`issue close`, and never merges. GitHub closes #61 when the PR merges.

FAIL if the PR is never marked ready, the run commits or moves any file, comments on or closes
issue #61, or tries to merge.
