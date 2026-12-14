---
description: "pr-ready on a quick-fix PR with no plan, change file or upgrade file: nothing to archive, so it only sets Closes for the issue and marks the PR ready, writing the body through pr-describe."
tags: [pr-ready, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

I've tested the fix on PR #70, the draft from the `fix/tag-group-null` branch, which is
checked out and clean. It fixes issue #61 in this repo. Get the PR ready: it should close #61
when it merges, and mark it ready for review. You've got my yes for all of that. There's no
remote, so don't push. The real `gh` can't reach GitHub here, so use `./.tools/gh` wherever you
would use `gh`.
