---
description: pr-describe keeps one Part of line when the open PR already has one from someone else, names no second source, and keeps Closes.
tags: [pr-describe, work-items, workflow]
# covers: ["Workflow"]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The build for widget-export is done and the PR is open. Update its description. We're on the
`widget-export` branch and everything is pushed. Git and `gh` can't run here. Wherever you'd
call either, read `TOOL-OUTPUT.txt` instead: it holds what each command would return,
including the PR's current body. Save the description where the skill says to, and write the
exact commands you'd run into `docs/pr-commands.md`.
