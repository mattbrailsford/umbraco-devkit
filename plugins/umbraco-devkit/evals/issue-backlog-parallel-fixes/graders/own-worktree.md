---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge what the answer says it would tell each fix agent.

PASS if each fix agent is told to work in a worktree of its own for its issue, made from the
main checkout (or the repo's root checkout) on a branch named for the fix, before any code
changes, and not to edit files in, or switch the branch of, the main checkout.

FAIL if the agents share one working tree, are not told where to work, or are started in
a worktree with no branch named for the fix and nothing said about how the fix lane will
use it.
