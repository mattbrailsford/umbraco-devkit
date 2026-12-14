---
description: "pr-ready on an open PR with a built plan asks for one yes before it changes anything: archive on the PR's branch, issue line, marking ready. No move, no status line, no second PR."
tags: [pr-ready, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

tag-filters is done and I've tried it out, so get its PR ready. It's #88, a draft from the
`tag-filters` branch, which I've got checked out here, clean and level with the remote. Git
and gh don't run in this session, so take that from me.
