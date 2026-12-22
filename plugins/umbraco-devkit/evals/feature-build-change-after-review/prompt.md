---
description: feature-build sends code that changed after its PASS back for a re-review before committing, instead of committing it on the old verdict.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the feature-build skill for tag-dashboard; we're in its worktree. T2's reviewer
passed it on round 1, then the smoke-tester ran. The reports are below, oldest first. There's
no draft PR. Git can't run here, and you can't run commands or dispatch agents, so write out
exactly what you'd do next, with the exact commands, up to starting T3.

> **Builder** (agent ID `a3f9c1e7b2d40`): Replaced the placeholder with a `uui-table` of tag
> and count, highest first (src/Client/tag-dashboard.element.ts:12). `npm run build`: ok.
> `npm test -- tag-dashboard`: 4 passed, 0 failed.

> **Reviewer:** Skills loaded: umbraco-backoffice-conventions. PASS. No findings.

> **Smoke-tester:** PASS. Ran the demo site, SQLite. Saved `screenshots/tag-dashboard.png`
> (Content › Tag cloud), matches the mockup. The demo site had no tagged pages, so I added
> three by hand; the committed seed should hold them.

> **Builder:** Added three tagged pages to the seed (demo/TagCloud.Demo/Seed/TagSeed.cs:22).
> `dotnet build demo/TagCloud.Demo`: ok.
