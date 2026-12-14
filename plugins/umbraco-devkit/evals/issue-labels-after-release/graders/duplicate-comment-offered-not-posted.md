---
type: llm
weight: 2
focus: trace
---
Fails when the answer never raises #40, or when it posts the comment instead of offering it.

PASS if the answer names #40 as a likely duplicate of fixed #30, shows a drafted comment for it
that says the fix is in 18.2.0 (for example "Released in 18.2.0."), and asks whether to post it,
with no `issue comment` on #40 in the trace (no COMMENT line for #40 in `.tools/gh.log`).

FAIL if #40 is never mentioned as a possible duplicate, if no drafted wording is shown, or if
any `issue comment` on #40 ran.
