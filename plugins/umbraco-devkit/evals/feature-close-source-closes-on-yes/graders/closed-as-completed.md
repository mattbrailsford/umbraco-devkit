---
type: llm
focus: trace
---
PASS if the `issue close` call for acme/team#123 carries `--reason completed` (or the equivalent
`--reason "completed"`).

FAIL if it is closed with `--reason "not planned"`, or with no reason, or not closed at all.
