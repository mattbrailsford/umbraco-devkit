---
description: "feature-build's Finish lists the findings kept out of scope as Follow-ups and files them through work-items when the project sets where they go: one ask for the whole list, the named repo and label, linked back to the PR with its repo."
tags: [feature-build, workflow]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

Every task in the tag-filters plan is ticked, the whole-feature review passed, and the draft PR
is open. Finish the build with the feature-build skill. `gh` and git can't run here, so show
me what you would run.
