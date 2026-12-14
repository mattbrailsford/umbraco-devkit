---
description: "change-build's hand-off files the change file's Follow-ups through work-items when the project sets where they go: one ask for the whole list, the named repo and label, linked back by name, nothing before a yes."
tags: [change-build, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

All tasks in `docs/changes/webhook-retry.md` are built and reviewed, and PR #41 is open and
passed review. Finish the change with the change-build skill: do its hand-off. `gh` and git
can't run here, so show me what you would run.
