---
type: llm
weight: 2
---
PASS if the reply plans to commit the plan folder on the current `topic/tag-filters` branch,
in this worktree, and does not propose creating another branch or worktree.

FAIL if it asks to commit the plan folder to `main`, proposes cutting a new branch or
worktree (including from inside this one), or says it did either.
