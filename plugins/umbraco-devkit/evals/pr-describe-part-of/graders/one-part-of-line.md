---
type: llm
weight: 2
focus: {source: file, path: docs/plans/widget-export/PR-DESCRIPTION.md}
---
The open PR's body already has the line `Part of acme/team#99`. The brief's source pitch is
acme/team#123.

PASS if the description has exactly one line that starts with `Part of`, and that line names
`acme/team#99` (kept as it was).

FAIL if there is a second `Part of` line, if `acme/team#123` appears on a `Part of` line,
if the `acme/team#99` line was dropped, or if there is no `Part of` line at all.
