---
description: "plan-archive on a plan whose PR merged and was never archived: archives it on a short-lived branch (never on trunk) with a Shipped status line naming the merged PR, asks no why and saves no 'dropped' reason, and closes the still-open source pitch as completed with the one yes."
tags: [plan-archive, workflow]
# covers: []
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

Tag filters shipped last week in PR #88, but I merged it without running anything first, so
its plan is still in docs/plans. Get it archived. I've read what you'd change and I'm fine
with all of it, including closing the pitch it was for. There's no remote, so don't push.
The real `gh` can't reach GitHub here, so use `./.tools/gh` wherever you would use `gh`. The plain `git` command is blocked here, so use `./.tools/git` wherever you would use `git`.
