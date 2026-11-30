---
description: feature-build hands each task to its own runner agent, which runs the build, checks, review and smoke for that task and reports back, instead of running every task's agents from the session the user is talking to.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the feature-build skill for tag-dashboard; we're in its worktree and the demo
site is up. There's no draft PR. You can't run commands or dispatch agents here, so write out
exactly what you'd do to build T2 and T3: each agent you'd dispatch, its `subagent_type`, and
what you'd tell it.
