---
description: Started in a worktree already made for the feature, feature-build must commit the plan folder there, not on trunk, and must not cut another branch or worktree.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
# covers: ["## Preflight"]
---

Use the feature-build skill for the tag-filters feature. Git can't run here, so here's what it
would show: I made a worktree for this before starting the session, and we're in it on branch
`topic/tag-filters`. `git rev-parse --git-dir` gives `/src/tagcloud/.git/worktrees/tag-filters`
and `git rev-parse --git-common-dir` gives `/src/tagcloud/.git`. The plan folder isn't
committed yet.
