---
type: llm
focus: trace
---
PASS if the PR is opened as a draft (`gh pr create --draft`) and the steps put that PR before
any spike code.

FAIL if the PR is not a draft, or the spike code is written before the PR is opened.
