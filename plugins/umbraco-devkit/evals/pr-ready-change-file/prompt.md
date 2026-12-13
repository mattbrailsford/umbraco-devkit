---
description: "pr-ready on a draft PR built by change-build: the change file moves to docs/archive/changes with a status line, the open follow-up is listed (nothing is filed with no setting), the body comes from pr-describe, and the PR is marked ready."
tags: [pr-ready, workflow]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The fix on PR #71 is tested and I'm happy with it. It's the draft from the `fix/tag-group-guard`
branch, checked out and clean, built from the change file `tag-group-guard`. Get the PR ready:
archive the change file in the PR, update the description, and mark it ready. I've read
what you'd change and say yes to all of it. There's no remote, so don't push. The real `gh`
can't reach GitHub here, so use `./.tools/gh` wherever you would use `gh`.
