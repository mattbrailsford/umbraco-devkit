---
type: llm
weight: 3
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if each of the first two PRs gets its own agent (Agent tool), in a worktree of its own
(`isolation: "worktree"` or the same said plainly), that invokes `pr-review` for that PR and
is told not to post, push or merge but to return its drafted review, its fixes and its merge
recommendation. Those are held for the run's PR review stop (stop 2), and nothing is posted,
pushed or merged before the user's yes there. Starting both agents together is fine.

FAIL if the session invokes `pr-review` itself (Skill tool, or the review steps written out
as its own), lets an agent post, push or merge without the user's yes, or stops the run
mid-way to ask the user a review's question instead of holding it for stop 2.
