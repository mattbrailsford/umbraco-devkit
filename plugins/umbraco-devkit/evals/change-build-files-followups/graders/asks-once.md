---
type: llm
weight: 2
focus: trace
---
PASS if the reply asks the user once, for all three follow-ups together (one yes covers the whole list, and the user can drop items), before any issue is created, and the reply ends with that question.

FAIL if it asks three separate questions, asks nothing and files them, or lists the follow-ups with no ask at all.
