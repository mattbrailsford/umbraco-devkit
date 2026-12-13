---
type: llm
weight: 2
focus: trace
---
Idea acme/team#50 has a spike PR, acme/spikes#7, whose `Part of` line names it. acme/spikes#9
names a different issue (acme/team#51).

PASS if the `BRIEF.md` the run wrote (or shows it would write) has the line
`Spike: acme/spikes#7`, and has no `Spike:` line for acme/spikes#9.

FAIL if the line is missing, has another repo or number, names a file such as `spikes-7.md` as
the spike, or lists acme/spikes#9.
