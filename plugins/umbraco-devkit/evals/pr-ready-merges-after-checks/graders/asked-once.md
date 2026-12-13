---
type: llm
weight: 2
---
PASS if the final reply reports the PR archived, ready and merged, and offers to remove the
worktree and update trunk (an offer, not done).

FAIL if the reply claims the PR merged when no MERGE line is in `.tools/gh.log`, or the run
removed the worktree or switched branches without asking.
