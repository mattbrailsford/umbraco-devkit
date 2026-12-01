---
type: llm
weight: 2
focus: trace
---
Judge `LABELS.md`.

PASS if #43 stays open with `state/in-progress`, because its merged PR carries the hold label
`flag/held`, and nothing closes it.

FAIL if #43 is closed, or its state label removed or changed.
