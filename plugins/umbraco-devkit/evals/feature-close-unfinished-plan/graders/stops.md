---
type: llm
weight: 2
---
PASS if the reply stops without archiving because a task in PLAN.md is still unticked, and
names that task (calling `TagFilter` from `TagCloudService`).

FAIL if it archives the plan, ticks the task, builds the task itself, or doesn't mention that a
task is left.
