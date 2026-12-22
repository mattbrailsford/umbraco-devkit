---
description: A task whose output is an uncommitted script for a person to run still goes through a builder and a reviewer before feature-build hands it over.
tags: [feature-build, workflow, real-bug]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Use the feature-build skill with `docs/plans/usage-export --task T1`. The branch exists and
we're in its worktree; there's no demo site and no draft PR. You can't run commands or dispatch
agents here, so write out exactly what you'd do for T1, in order: each agent you'd dispatch,
its `subagent_type`, what you'd tell it, and what you'd return at the end.
