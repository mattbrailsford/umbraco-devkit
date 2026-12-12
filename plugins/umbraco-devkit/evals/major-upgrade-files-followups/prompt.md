---
description: "major-upgrade's hand-off files the upgrade file's Follow-ups through work-items when the project sets where they go: one ask for the whole list, the named repo and label, linked back by name, nothing before a yes."
tags: [major-upgrade, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

All tasks in `docs/upgrades/v18.md` are built and reviewed, and PR #52 is open and CI
passed. Finish the upgrade with the major-upgrade skill: do its hand-off. `gh` and git can't
run here, so show me what you would run.
