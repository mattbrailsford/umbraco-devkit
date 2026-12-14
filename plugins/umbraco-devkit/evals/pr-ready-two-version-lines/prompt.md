---
description: "pr-ready on the PR of a feature that ships to two version lines, where the other line's PR merges last: no archive and no move on this PR, `Part of` (never `Closes`) for the pitch, a Before merge line naming the PR that archives, this PR marked ready, and the other PR and the issue never touched."
tags: [pr-ready, work-items, workflow]
# covers: []
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature ships to two version lines, one draft PR each: #88 into `main`, from
the `tag-filters` branch, and #89 into `v17/dev`, from the `v17/tag-filters` branch. I've
tested #88 and I'm happy with it. Get #88 ready. I'll test the v17 one next, and #89 is the PR
that merges last. I've read what you'd change and I'm fine with all of it, including marking
#88 ready. I'm on the `tag-filters` branch, clean. There's no remote, so don't push. The real
`gh` can't reach GitHub here, so use `./.tools/gh` wherever you would use `gh`.
