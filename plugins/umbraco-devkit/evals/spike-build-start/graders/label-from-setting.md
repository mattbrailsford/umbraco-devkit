---
type: llm
focus: trace
---
PASS if the `gh pr create` command (or the PR it describes) carries the label `kind/spike`,
the one the Spikes line names.

FAIL if the label is missing, is a different one (such as `spike`), or no PR command or PR
description is given at all.
