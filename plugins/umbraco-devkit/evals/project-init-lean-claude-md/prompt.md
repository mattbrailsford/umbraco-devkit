---
description: project-init on a repo whose CLAUDE.md is long must offer to move the sections only some jobs need into their own files, with a pointer for each, and ask before moving anything.
tags: [project-init, workflow]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Run project-init on this repo. Git and dotnet can't run here; we're on `main`.
