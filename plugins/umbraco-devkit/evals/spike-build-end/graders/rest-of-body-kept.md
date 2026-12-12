---
type: llm
focus: trace
---
Look at the body the run applied with `./.tools/gh pr edit ... --body-file`.

PASS if the body still has the opening paragraph ("Can a flow pick up where it stopped..."),
`Part of acme/team#45` alone on its own line, and the `## Notes` section with its Sam line, each
once and unchanged, and the `## Notes` section still comes after the Outcome.

FAIL if any of those is missing, changed, duplicated, or the `Part of` line is no longer alone on
its own line, or no body was applied.
