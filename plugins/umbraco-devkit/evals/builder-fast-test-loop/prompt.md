---
description: While building a task, the builder reruns its unit or component spec and runs the task's e2e test only once more at the end, not on every fix.
tags: [builder, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit]
---

This repo is my Umbraco 17 package. Use the builder agent to build task 2 of the card-layout
plan. The demo site is already running on https://localhost:44331. Neither npm nor npx can run
here, so have it list, in its report, the commands it would run while building the task, in
order, including any it would repeat as it fixes failures.
