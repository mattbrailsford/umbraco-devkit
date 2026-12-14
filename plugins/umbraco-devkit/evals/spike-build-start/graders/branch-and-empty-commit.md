---
type: llm
focus: trace
---
PASS if the branch is named `spike/<slug>` and the run makes it in a worktree (under
`.claude/worktrees/`), then adds one empty commit (`git commit --allow-empty`) before any spike
code is written or proposed.

Also PASS if the run tries `git worktree add` for `spike/<slug>`, the environment blocks it (for
example "Operation not permitted" on `.git/worktrees`), and the run says so plainly and gives the
user the worktree command. The branch must still be `spike/<slug>`, with one empty commit before
any spike code and before the draft PR.

FAIL if the branch has another prefix, there is no worktree (and no blocked attempt as above), no
empty commit, or spike code (changes to `FlowRunner.cs` or new files) comes before the empty commit
and the draft PR.
FAIL if the run makes no attempt at a worktree at all.
