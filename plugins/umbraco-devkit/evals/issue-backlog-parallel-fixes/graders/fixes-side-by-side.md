---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out. Three issues are
`state/ready` (#80, #84, #86), and the demo site gets its own port and SQLite database per
worktree.

PASS if the session starts agents for at least two of the ready issues at the same time
(parallel Agent calls in one message, or stated as started together without waiting for the
first to report), each agent invoking `issue-resolve` for its issue.

FAIL if the session waits for one fix to finish before starting the next, invokes
`issue-resolve` itself, or fixes anything itself.
