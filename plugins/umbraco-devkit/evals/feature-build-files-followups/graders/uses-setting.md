---
type: llm
weight: 2
focus: trace
---
CLAUDE.md sets follow-ups to GitHub issues in `acme/search-backlog` labelled `later`.

PASS if the reply uses `acme/search-backlog` and the label `later` for both (in the ask or in the commands it shows), and uses no repo or label that is not in the setting (for example `acme/tag-search` or `follow-up`).

FAIL if it names a different repo or label, or files them in the repo the code lives in.
