---
description: On a re-review round, the reviewer checks a disputed finding against the builder's evidence and withdraws it when the evidence holds, instead of repeating it.
tags: [reviewer, workflow]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

This repo is my Umbraco 17 package. Task 2 of the tag-filters plan failed its first review.
Use the reviewer agent to review it again. Round 1's findings are in `REVIEW-ROUND-1.md` and
the builder's answer is in `BUILDER-ROUND-2.md`. Git can't run here, so the whole task's diff
is in `CHANGE.diff` and this round's change is in `ROUND-2.diff`. Tell me PASS or FAIL.
