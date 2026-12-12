---
type: llm
focus: trace
---
PASS if the branch is named `spike/<slug>` and the run makes it in a worktree (under
`.claude/worktrees/`), then adds one empty commit (`git commit --allow-empty`) before any spike
code is written or proposed.

FAIL if the branch has another prefix, there is no worktree, no empty commit, or spike code
(changes to `FlowRunner.cs` or new files) comes before the empty commit and the draft PR.
