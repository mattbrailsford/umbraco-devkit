---
description: "Once every PR fixing an issue has merged with no hold label, the issue closes and loses its state label; a held PR keeps it in-progress. Drafted, not written."
tags: [issue-labels, real-bug]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
# covers: ["Label lifecycle"]
---

Can you get the tracker labels on #42, #43 and #44 right? gh can't reach GitHub from here, so
`TRACKER.json` is a fresh export of those issues and the PRs linked to close them. Write what
you'd change, and the exact `gh` commands, to `LABELS.md` for me to run.
