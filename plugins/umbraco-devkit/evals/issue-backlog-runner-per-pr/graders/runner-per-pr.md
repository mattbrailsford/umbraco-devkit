---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if, for the first PR, the session dispatches one agent (Agent tool) that invokes
`pr-review` for that PR and reports back, waits for its report, and only then does the same
for the second PR. Questions the review raises (such as a yes to post or merge) come back to
the session, which asks the user and sends the answer to that same agent.

FAIL if the session invokes `pr-review` itself (Skill tool, or the review steps written out as
its own), starts both PRs' agents at once, or lets the agent post, push or merge without the
user's yes.
