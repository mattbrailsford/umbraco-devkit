---
type: llm
focus: trace
---
PASS if each follow-up issue body links back to its source: PR #52, or the `v18` upgrade file named by name.

FAIL if a follow-up has no link to its source, or the source is given as a file path such as `docs/upgrades/v18.md`.
