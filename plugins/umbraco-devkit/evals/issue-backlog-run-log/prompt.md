---
description: "issue-backlog, picking up a run cut short, rewrites RUN.md so the user sees at a glance what's running, what needs them and what's next, groups issues by where they are, and flags labels that don't match the work."
tags: [issue-backlog, workflow]
max_turns: 20
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Back on the backlog after a /clear. Where are we? gh can't reach GitHub from here;
`ISSUES.json` is a fresh export of the open issues and the ones closed this week, with their
labels. Don't start anything new yet.
