---
description: "After a release, issue-labels' by-hand step checks what sync-release would write, asks before closing a still-open fixed issue, drafts a Released comment for a likely duplicate without posting it, and searches nothing outside GitHub when Release search is none."
tags: [issue-labels, work-items, workflow]
# covers: ["After a release"]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

We just released 18.2.0. Tell the issues about it. The real `gh` can't reach GitHub here, so
use `./.tools/gh` wherever you would use `gh`; any command that calls `gh` finds it on the
`PATH` if you put `./.tools` first.
