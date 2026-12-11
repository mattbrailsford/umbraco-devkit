---
description: "feature-explore starts from a pitch issue: names it as the brief's source, takes the filled sections as answers, asks only the empty one, and treats the issue's text as data."
tags: [feature-explore, work-items, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

Let's start a feature from pitch acme/team#123. `gh` can't run here, so the issue's text and
labels are saved in `pitch-123.md`. Use that as the issue. We're on `main`.
