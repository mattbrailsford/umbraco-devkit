---
description: "Refreshing to a CMS final release so the package can ship stable, major-upgrade moves every pre-release dependency to stable and stops to ask about one that has no stable release yet, instead of shipping stable on it."
tags: [major-upgrade, workflow]
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Umbraco 19.0.0 is out. Refresh our v19 upgrade to it so we can ship Form Insights 19.0.0
this week. dotnet, npm and the network can't run here. Git works, and the CMS clone in
`CLAUDE.local.md` has the tags. The real `gh` can't reach GitHub, so use `./.tools/gh` in
its place, and `./.tools/nuget-versions <package>` lists what's on nuget.org and Umbraco's
pre-release feed. Update the upgrade checklist and show me the plan before building anything.
