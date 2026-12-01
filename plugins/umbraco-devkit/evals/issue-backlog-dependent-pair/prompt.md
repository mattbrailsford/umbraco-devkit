---
description: "When one approved fix needs another's change, the run builds it on the other's branch, shows them as a pair, and merges them in order."
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Process the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open issues and
pull requests; everything is already triaged and investigated, so assume I say yes to every
approach as written in the issues. You can't call agents or run commands here, so write out
what you'd do from the approvals to the merges: every tool call, what you'd tell each agent,
and how the PR review stop would look.
