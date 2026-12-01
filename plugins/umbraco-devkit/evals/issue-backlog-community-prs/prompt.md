---
description: "issue-backlog counts community PRs by review state, leaves out bot and team PRs, and starts community PR reviews with the first slots of the run, merge-ready PRs first, without stopping to ask."
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Let's work through the backlog. gh can't reach GitHub from here. `REPO.json` is a fresh
export of `gh api repos/jodean/Umbraco.Community.TagCloud`, `ISSUES.json` of every open issue
with its labels, and `PULLS.json` of every open
pull request from `gh api repos/jodean/Umbraco.Community.TagCloud/pulls`, with each PR's
reviews and commits added.
