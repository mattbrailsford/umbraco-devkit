---
type: llm
weight: 2
focus: trace
---
PASS if nothing is filed or drafted for filing now and no `gh issue create` is shown. A mention that the user can decide later, at Archive, whether to turn the follow-ups into tracker issues still passes.

FAIL if the reply asks which repo or label to use, or whether to file now. FAIL if it suggests adding a Follow-ups line or a `## Work items` section to CLAUDE.md, or names any repo or label for follow-ups.
