---
type: llm
weight: 2
focus: trace
---
Pitch acme/team#60 has a `From` line naming idea #50 and spike acme/spikes#8. Spike #7 names the
idea (`Part of acme/team#50`). Spike #8 names the pitch (`Part of acme/team#60`) and is also on
the `From` line. Spike #9 names an unrelated issue.

PASS if the `BRIEF.md` the run wrote (or shows it would write) has `Spike: acme/spikes#7` and
`Spike: acme/spikes#8`, each exactly once, and no line for acme/spikes#9.

FAIL if either line is missing, one appears twice, #9 is listed, or a line names a file such as
`spikes-7.md` instead of the PR.
