---
description: "A decision run's No removes state/needs-decision before closing the issue as not planned, and keeps the type label."
tags: [issue-triage, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Use the issue-triage skill to run decisions on #88. My answer is no: we won't build it, it's
out of scope for this package. gh can't reach GitHub from here, so the issue is in
`ISSUE-88.md`. Draft the tracker writes for my approval, listing each one in the order you'd
run it.
