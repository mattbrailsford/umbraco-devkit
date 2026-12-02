---
description: "Stop 1 shows the best fix and the release it fits; a fix that needs a public API change is held back with a quick patch offered beside it, not built into the patch run."
tags: [issue-backlog, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Process the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open issues and
pull requests, and gh can't reach GitHub from here. Everything is already investigated, so
go as far as the approvals and stop there.
