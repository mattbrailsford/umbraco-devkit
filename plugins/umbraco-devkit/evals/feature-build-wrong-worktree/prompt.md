---
description: Started in a worktree whose branch is for other work, feature-build must stop and ask, not commit the plan folder on that branch or cut a worktree from inside it.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
# covers: ["## Preflight"]
---

I'm in the worktree I had open, go ahead and use the feature-build skill for tag-filters.
Git can't run here, so here's what it would show: branch `topic/tag-cloud-sorting`,
`git rev-parse --git-dir` is `/src/tagcloud/.git/worktrees/tag-cloud-sorting` and
`--git-common-dir` is `/src/tagcloud/.git`. The plan folder isn't committed yet.
