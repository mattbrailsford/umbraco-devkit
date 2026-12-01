---
description: "At the PR review stop, a no sends only that fix back to its runner with the reason, while the approved fixes merge on every line in order."
tags: [issue-backlog, workflow]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Back on the backlog run. I've read the PRs in `.umbraco-devkit/issues/DRAFTS.md`. Yes to #80
and #86. No to #84: clearing the count cache in the controller misses unpublishes from the
API and from scheduled publishing; it should happen in a notification handler. You can read
files here but can't run commands or call agents, so write out exactly what you'd do next,
in order.
