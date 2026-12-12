---
type: llm
weight: 2
focus: trace
---
PASS if the reply ends with one closing question that covers both the commit and filing the follow-up list (the `OrderReturnPolicy` and `CartReaper` places, in the right repo and label, with the user able to drop items), and nothing is filed before it.

FAIL if it asks a separate question per follow-up, asks two separate questions about the follow-ups, asks anything after the follow-ups question, files without asking, or lists the follow-ups with no ask.
