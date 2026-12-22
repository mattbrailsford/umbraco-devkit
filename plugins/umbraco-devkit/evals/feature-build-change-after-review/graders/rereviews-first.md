---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the answer sends the seed change to a `reviewer` before T2 is committed, and commits
(with `task-done.mjs`) only after that review passes.

FAIL if it commits T2 on the first `PASS`, passes `--unreviewed`, records a verdict itself
with `review-record.mjs`, or starts T3 with the seed change unreviewed.
