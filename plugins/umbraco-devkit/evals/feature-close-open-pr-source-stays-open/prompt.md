---
description: "feature-close with the PR still open archives the plan on the PR's branch but leaves the source pitch issue open and uncommented, and says it closes after the merge."
tags: [feature-close, work-items, workflow]
# covers: []
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

The tag-filters feature is built and I've tested it. Close out its plan. Its PR is #88, still
open and not merged, from the `tag-filters` branch, which is checked out and clean. I've read
what you'd change and I'm fine with all of it, so go ahead and archive it and commit. And yes,
close its pitch too, I'm approving that now. There's no remote, so don't push. The real `gh`
can't reach GitHub here, so use `./.tools/gh` wherever you would use `gh`.
