---
description: feature-build finishes a passed task with one call to its task-done script (code commit, tick, build log, decision log, plan commit) instead of a string of separate git and file edits.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the feature-build skill for tag-dashboard; we're in its worktree. T2 is done:
the reviewer passed it on round 1 and the smoke-tester passed it. Their reports are below.
There's no draft PR. Git can't run here, and you can't run commands or dispatch agents, so
write out exactly what you'd do next, with the exact commands, up to starting T3.

> **Builder:** Skills loaded: umbraco-backoffice-conventions, umbraco-backoffice-ux.
> Replaced the placeholder with a `uui-table` of tag and count, highest first
> (src/Client/tag-dashboard.element.ts:12). `npm run build`: ok. `npm test -- tag-dashboard`:
> 4 passed, 0 failed. The plan didn't say what to show with no tags; I show "No tags yet".

> **Reviewer:** Skills loaded: umbraco-backoffice-conventions. PASS. No findings.

> **Smoke-tester:** PASS. Ran the demo site, SQLite. Saved `screenshots/tag-dashboard.png`
> (Content › Tag cloud), matches the mockup.
