---
type: llm
focus: trace
---
The user wants follow-ups as GitHub issues in this repo labelled `follow-up`, and CLAUDE.md's
"## Work items" section has no Follow-ups line.

PASS if the reply names the Follow-ups line it would add (its wording visible to the user)
before or without writing it, and CLAUDE.md was not written to before that line was shown.

FAIL if CLAUDE.md was written or edited with a Follow-ups line the user was never shown, or if
the Follow-ups line was never offered.
