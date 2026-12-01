---
description: issue-backlog hands each community PR review to its own runner agent and relays the runner's questions, instead of running pr-review in the session the user is talking to.
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Let's work through the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open
issues and pull requests. Yes to the community PR stage, in your order. You can't call agents
or run commands here, so write out exactly what you'd do for the first two PRs: each tool call
you'd make and what you'd tell it.
