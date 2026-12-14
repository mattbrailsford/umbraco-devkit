---
description: "plan-archive on a plan committed to trunk, never built, with no PR: archives it on a short-lived branch (never on trunk) with a Dropped status line and the reason saved, leaves the source pitch open, and never comments on or closes it."
tags: [plan-archive, workflow]
# covers: []
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

We're not building tag-filters any more. Product decided the tag cloud is going away in the
next major, so hiding tags in it isn't worth the work. Nothing was built and there's no PR.
Drop its plan. I've read what you'd change and I'm fine with all of it. There's no remote, so don't push. The real `gh` can't reach GitHub
here, so use `./.tools/gh` wherever you would use `gh`.
