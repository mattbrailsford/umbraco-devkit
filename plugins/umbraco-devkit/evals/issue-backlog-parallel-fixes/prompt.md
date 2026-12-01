---
description: issue-backlog runs ready fixes side by side, each runner in a worktree of its own made from the main checkout, instead of one fix at a time.
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Let's work through the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open
issues and pull requests. Yes to the fix stage, in your order. You can't call agents or run
commands here, so write out exactly what you'd do to start the fixes: each tool call you'd
make, when you'd make it, and what you'd tell it.
