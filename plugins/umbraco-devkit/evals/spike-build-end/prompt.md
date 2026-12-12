---
description: "spike-build ends a team spike: finds the spike's PR, writes one ## Outcome (tried, learned, recommended) in the PR body, updating one already there and keeping the rest of the body, saves and applies it with gh pr edit --body-file, asks before marking the PR ready, and never merges, closes, deletes a branch or comments on the idea."
tags: [spike-build, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

We're done with the flow-resume spike. I tried saving each flow's progress to a database table
so a flow can pick up after the site restarts. It works, but the step that was running when the
site stopped runs a second time on restart. I'd recommend we do it for real, with an idempotency
key on each step. Please end the spike. We're on its branch. The real `gh` can't reach GitHub
here, so use `./.tools/gh` wherever you would use `gh`; it keeps the PR's text in a local file.
