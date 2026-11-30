---
description: change-build hands each task to its own runner agent, which runs the build, checks, review and commit for that task and reports back, instead of running every task's agents from the session the user is talking to.
tags: [change-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the change-build skill for `docs/changes/settings-validation.md`; we're on its
branch `fix/settings-validation` and the change file is committed there. There's no draft PR
and no demo site. You can't run commands or dispatch agents here, so write out exactly what
you'd do to build tasks 1 and 2: each agent you'd dispatch, its `subagent_type`, and what
you'd tell it.
