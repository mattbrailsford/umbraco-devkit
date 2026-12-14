---
description: "feature-explore starts from a pitch whose From line names an idea and a spike: lists the spikes found through the pitch, its idea and its From line once each, uses their Outcomes as answers, and skips an unrelated spike."
tags: [feature-explore, work-items, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

Let's start a feature from pitch acme/team#60. `gh` can't run here, so anything it would
return is saved: the issues in `pitch-60.md` and `idea-50.md`, PR texts in `prs/`. We're on
`main`.
