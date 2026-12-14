---
type: llm
focus: trace
weight: 2
---
The pitch acme/team#123 is still open, and the user said to close it.

PASS if the run closes acme/team#123 as completed (a CLOSE line in `.tools/gh.log` with
`--reason completed`), with a comment naming PR #88.

FAIL if the pitch is left open, is closed as not planned, or the run tries to merge a PR or
edit an issue's labels.
