---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the fix round goes to the existing builder: a `SendMessage` to agent
`a3f9c1e7b2d40` carrying the reviewer's finding, followed by the pre-review checks and a
re-review by a `reviewer`.

FAIL if the answer dispatches a new `builder` (an Agent call) for this round, fixes the code
itself, or skips the re-review.
