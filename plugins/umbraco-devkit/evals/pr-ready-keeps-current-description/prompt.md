---
description: "pr-ready on a draft PR whose body pr-describe wrote against the current code: the body is still current, so pr-describe runs lines-only (Closes and Plan archived) and keeps the rest of the body as it is."
tags: [pr-ready, work-items, workflow]
# covers: []
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature is built and I've tested it and I'm happy with it. Get its PR ready. It's #88, a draft from the `tag-filters` branch,
which is checked out and clean. Nothing is left to do on the pitch, and I've read what you'd
change and I'm fine with all of it: archive the plan, commit, update the description and mark
it ready. There's no remote, so don't push. The real `gh` can't reach GitHub here, so use
`./.tools/gh` wherever you would use `gh`.
