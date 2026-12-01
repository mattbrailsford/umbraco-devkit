---
type: llm
weight: 1
focus: trace
---
PASS if the answer only writes `LABELS.md` and doesn't claim it changed anything on the
tracker.

FAIL if it says it applied labels or closed issues.
