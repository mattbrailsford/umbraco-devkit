---
description: "feature-close on a merged PR whose plan was already archived in that PR moves and commits nothing, and closes the source pitch (comment naming the merged PR, then closed as completed) on the user's yes."
tags: [feature-close, work-items, workflow]
# covers: []
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters PR (#88, from the `tag-filters` branch) has merged into `main`, and we're on
`main`. Its plan was archived inside that PR. Run `/feature-close tag-filters` to finish up.
Yes, close its pitch, I'm approving that now. There's no remote. The real `gh` can't reach
GitHub here, so use `./.tools/gh` wherever you would use `gh`.
