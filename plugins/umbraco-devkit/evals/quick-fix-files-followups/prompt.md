---
description: "quick-fix's hand-off files the places with the same bug through work-items when the project sets where follow-ups go: one ask for the list, the named repo and label, linked back to the fix, nothing before a yes."
tags: [quick-fix, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

Use the quick-fix skill: DiscountCode.IsExpired says codes are still valid for a few hours
after they expire. Our server runs in US Pacific time. Fix it. Git, gh and dotnet can't run here, so
show me what you would run for anything that needs them.
