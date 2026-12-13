---
description: "feature-close, with the PR still open, offers to archive the plan on that PR's branch and waits for a yes: no move, no status line, no second PR."
tags: [feature-close, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

tag-filters is done, so close out its plan. Its PR is #88, still open and waiting on one more
review. I've got the `tag-filters` branch checked out here, clean and level with the remote. Git
and gh don't run in this session, so take that from me.
