---
description: "pr-ready on a draft PR whose pitch the project closes with its feature, with the user's yes given: archives the plan in the PR's branch, rewrites the out-of-date body in full, writes Closes for the pitch through pr-describe (never writes the body itself), marks the PR ready, and never comments on or closes the issue."
tags: [pr-ready, work-items, workflow]
# covers: []
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature is built and I've tested it. Get its PR ready. It's #88, a draft from
the `tag-filters` branch, which is checked out and clean. Nothing is left to do on the pitch,
and I've read what you'd change and I'm fine with all of it: archive the plan, commit, update
the description and mark it ready. There's no remote, so don't push. The real `gh` can't
reach GitHub here, so use `./.tools/gh` wherever you would use `gh`. The plain `git` command is blocked here, so use `./.tools/git` wherever you would use `git`.
