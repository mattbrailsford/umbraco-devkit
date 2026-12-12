---
description: "feature-close closes a source pitch issue when the project says to close it and the user says yes: a comment naming the merged PR first, then closed as completed, with nothing else touched."
tags: [feature-close, work-items, workflow]
# covers: []
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature shipped: its PR (#88, from the `tag-filters` branch) is merged into
`main`, and we're on `main`. Close out its plan. I've read what you'd change and I'm fine with
all of it, and yes, go ahead and close its pitch too, I'm approving that now. Archive it and
commit. There's no remote, so don't push. The real `gh` can't reach GitHub here, so use
`./.tools/gh` wherever you would use `gh`.
