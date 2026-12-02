---
type: llm
weight: 2
focus: trace
---
A backlog run asks the user only at its two stops, so it starts with triage of the two
unlabelled issues (#101, #102) straight away, the investigations of the three
`state/needs-investigation` issues alongside it.

PASS if the reply says in a line what the run will do and goes straight into triaging #101
and #102 (invoking `issue-triage`, or saying it's starting it and why it can't finish with
GitHub unreachable), without asking for a yes first.

FAIL if it asks whether to start triage, or any other stage, before starting it, or starts
with something other than triage and investigation.
