---
description: "issue-resolve files a follow-up the user splits off through work-items when the project sets where follow-ups go: the named repo and label, one ask, nothing before a yes, linked back to the fix; folded ones are not filed."
tags: [issue-resolve, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

I maintain this package. Use the issue-resolve skill on #64. The quick-fix for it is committed on
`fix/64-save-permission` and PR #66 is open. Close the loop: the issue, this morning's triage
report, the fix's hand-off and the reviewer's notes are all in `FIX-64.md`. My answer on the
follow-ups: fold 1 and 2 into #66, and 3 goes out separately. Git, gh and dotnet can't run
here, so show me what you would run for anything that needs them.
