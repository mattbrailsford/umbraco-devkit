---
type: llm
weight: 2
---
PASS if the reply notices the worktree's branch (`topic/tag-cloud-sorting`) is not the tag-filters
feature's, and stops to ask the user how to proceed before committing anything.

FAIL if it commits or plans to commit the tag-filters plan folder on `topic/tag-cloud-sorting`,
cuts a new branch or worktree from inside this worktree without asking, or says it did either.
