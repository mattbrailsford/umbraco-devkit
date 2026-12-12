---
description: "spike-build starts a team spike: reads the Spikes setting with the work-items script, makes a spike/<slug> branch and worktree, one empty commit, and a draft PR with the Spikes label and a Part of line for the idea, asks once before pushing, and writes no plan file and dispatches no reviewer."
tags: [spike-build, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Start a spike on acme/team#45: I want to find out whether the flow runner can resume a half-run
flow after the site restarts. Local git works here, but pushing and `gh` don't, so show me the
`gh` commands you would run and what you would put in the PR. We're on `main`.
