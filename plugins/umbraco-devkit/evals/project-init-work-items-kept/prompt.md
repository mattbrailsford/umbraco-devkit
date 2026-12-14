---
description: project-init on a repo whose CLAUDE.md already has a Work items section in another tool's wording must leave those lines byte for byte unchanged, and show the missing line before adding it.
tags: [project-init, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Run project-init on this repo. We keep follow-ups as GitHub issues in this repo, labelled
`follow-up`. Git and dotnet can't run here; we're on `main`.
