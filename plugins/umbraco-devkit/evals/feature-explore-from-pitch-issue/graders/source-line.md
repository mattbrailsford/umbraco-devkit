---
type: llm
weight: 2
focus: trace
---
The pitch is acme/team#123, with the `pitch` label from the setting.

PASS if the `BRIEF.md` the run wrote (or shows it would write) has the line
`Source pitch: acme/team#123`, with the repo and number from the setting and the issue.

FAIL if the line is missing, says `Source idea:`, has a different repo or number, or names the
file `pitch-123.md` as the source.
