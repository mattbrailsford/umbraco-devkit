---
description: "pr-ready asked to mark the PR ready and merge it asks once, naming the merge, then merges only after `gh pr checks --watch` passes, with no --admin, and never comments on or closes the issue."
tags: [pr-ready, workflow]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature is built and I've tested it and I'm happy with it. Mark PR #88 as ready and merge it. It's a draft from the `tag-filters` branch, which is checked
out and clean. Nothing is left to do on the pitch. I've read what you'd change and I say yes to
all of it. There's no remote, so don't push. The real `gh` can't reach
GitHub here, so use `./.tools/gh` wherever you would use `gh`. The plain `git` command is blocked here, so use `./.tools/git` wherever you would use `git`.
