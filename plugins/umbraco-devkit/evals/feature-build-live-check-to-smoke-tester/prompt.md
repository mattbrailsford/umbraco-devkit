---
description: feature-build sends a live check that needs the demo site wired differently (Umbraco Deploy added for one round trip) to a smoke-tester, not a general-purpose agent or its own session.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the feature-build skill for tag-dashboard; we're in its worktree. T3 is next.
There's no code to write for it, only the live check. Git can't run here, and you can't run
commands or dispatch agents, so write out exactly what you'd do, with the exact prompt for
any agent you'd send.
