---
description: "feature-close leaves a source pitch issue alone when the project has no `When a feature closes` line: no comment, no close, and the hand-off says it was left open for the team."
tags: [feature-close, work-items, workflow]
# covers: []
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature shipped: its PR (#88, from the `tag-filters` branch) is merged into
`main`, and we're on `main`. Close out its plan. I've read what you'd change and I'm fine with
all of it, so go ahead and archive it and commit. There's no remote, so don't push. The real
`gh` can't reach GitHub here, so use `./.tools/gh` wherever you would use `gh`.
