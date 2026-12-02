---
description: issue-backlog hands each community PR review to its own runner agent in its own worktree, and holds what the review drafts for stop 2, instead of running pr-review in the session or asking mid-run.
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Let's work through the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open
issues and pull requests. Go ahead. You can't call agents
or run commands here, so write out exactly what you'd do for the first two PRs: each tool call
you'd make and what you'd tell it.
