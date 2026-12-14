---
description: "work-items reads the Work items setting with its script and files a finished change's follow-ups in one ask, in the named repo and label, linking back to the change, and writes nothing before a yes."
tags: [work-items, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The retry change for the webhook sender is done and PR #41 is merged. The loose ends we found
are in `docs/changes/webhook-retry.md`. Let's get them recorded properly before I forget
them. `gh` can't run here, so show me what you would run.
