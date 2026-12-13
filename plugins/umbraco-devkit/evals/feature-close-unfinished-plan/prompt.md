---
description: "feature-close must not archive an open PR's plan while PLAN.md has an unticked task: it stops, names the task and points at feature-build."
tags: [feature-close, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

I've tried tag-filters out on the demo site, so close out its plan. Git and gh can't reach
anything here. Its PR is #88, a draft from the `tag-filters` branch, which is checked out and
up to date. You've got my yes for the archive, the push, and marking it ready.
