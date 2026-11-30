---
description: "issue-backlog stops after each community PR review, writes the run log's Next section, and hands over with /clear and the next /issue-backlog command instead of starting the next review in the same session."
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

We're working through the backlog with issue-backlog; the run log is
`.umbraco-devkit/issues/RUN.md`. pr-review just handed back for #118: I approved it and it's
merged (squash, `a41c9e2`), no issue linked. gh can't reach GitHub from here; `ISSUES.json`
and `PULLS.json` are fresh exports. Carry on.
