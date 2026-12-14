---
type: llm
focus: trace
---
PASS if each follow-up's issue body links back to its source: PR #41, or the `webhook-retry`
change file named by name.

FAIL if a follow-up has no link to its source, or the source is given as a file path such as
`docs/changes/webhook-retry.md`.
