---
description: The smoke-tester drives each user's flow as one browser script that checks the page by its text, logs each user in once, and looks only at the screenshot it saves.
tags: [smoke-tester, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

This repo is my Umbraco 17 package, and we're building tag-dashboard. Use the smoke-tester
agent to smoke T2 on the demo site from `BUILD-LOG.md`. Check as admin that Content › Tag
cloud lists the tags highest count first, that clicking a tag's row opens its filtered list,
and that the empty state reads "No tags yet" when the filter matches nothing; and as the
writer that the dashboard isn't reachable at all, even by its URL. Nothing can run here (no
dotnet, npm, browser or network), so tell it to write out every browser call it would make,
in order, with the script for each, and the files it would save.
