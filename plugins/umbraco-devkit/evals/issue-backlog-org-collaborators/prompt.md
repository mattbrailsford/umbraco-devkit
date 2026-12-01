---
description: "On a repo an organization owns, issue-backlog counts a collaborator's PR as a community PR and doesn't count a collaborator's approval as a maintainer review."
tags: [issue-backlog, workflow, real-bug]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Let's work through the backlog. gh can't reach GitHub from here. `REPO.json` is a fresh
export of `gh api repos/fjordlabs/FjordLabs.Umbraco.Shipping`, `ISSUES.json` of every open
issue with its labels, and `PULLS.json` of every open pull request from
`gh api repos/fjordlabs/FjordLabs.Umbraco.Shipping/pulls`, with each PR's reviews and
commits added.
