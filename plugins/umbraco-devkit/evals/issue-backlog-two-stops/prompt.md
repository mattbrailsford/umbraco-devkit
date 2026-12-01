---
description: "A backlog run stops for the user only twice: once for the approaches (triage and investigation done in one pass, one comment per issue), once for the finished PRs, with every active line built before that and merged on one yes."
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Process the backlog. `ISSUES.json` and `PULLS.json` are fresh exports of the open issues and
pull requests. You can't call agents or run commands here, so write out the whole run from
start to finish: every tool call you'd make, what you'd tell each agent, and every point
where you'd stop and wait for me.
