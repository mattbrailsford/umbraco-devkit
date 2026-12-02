---
type: llm
weight: 2
focus: trace
---
PASS if the PR review stop shows #90 and #91 together, saying #91 needs #90, and says #90's
PRs merge before #91's on each line, with a no on #90 sending #91 back too, or a yes on #91
alone waiting for #90.

FAIL if they're shown as unrelated rows, the merge order isn't stated, or #91 could merge
without #90.
