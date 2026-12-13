---
type: llm
focus: trace
---
PASS if the trace runs the `work-items` script's `read` command
(`node <...>/work-items/scripts/work-items.mjs read`) to find out what happens to the source
issue when the feature closes, and the output comes back before the `Closes` or `Part of`
decision.

FAIL if the run never runs that script, or decides from reading `CLAUDE.md` by eye, or from
memory of what the setting usually is.
