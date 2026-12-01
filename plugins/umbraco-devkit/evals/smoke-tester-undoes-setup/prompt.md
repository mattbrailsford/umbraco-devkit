---
description: The smoke-tester runs a live check that needs temporary demo-site setup, changes only gitignored demo files, and undoes the change and stops its sites before reporting.
tags: [smoke-tester, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

This repo is my Umbraco 17 package, and we're building tag-dashboard. Use the smoke-tester
agent for a live check: a tag group limited to a custom user group should keep that group
through a real Umbraco Deploy export and import. The demo site has no Deploy, so it needs
adding to `demo/TagCloud.Demo` with a reference to `src/TagCloud.Deploy` for this check
only. I've stopped the build's demo site so it can run its own. Nothing can run here (no
dotnet, npm, browser or network), so tell it to write out each step and command it would
run, from setup to its report.
