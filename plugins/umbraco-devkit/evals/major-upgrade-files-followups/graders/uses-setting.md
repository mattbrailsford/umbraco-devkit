---
type: llm
weight: 2
focus: trace
---
CLAUDE.md sets follow-ups to GitHub issues in `acme/webhooks-backlog` labelled `later`.

PASS if the reply uses `acme/webhooks-backlog` and the label `later` for all three (in the ask or in the commands it shows), and uses no repo or label that is not in the setting (for example `acme/webhooks` or `follow-up`).

FAIL if it names a different repo or label, or files them in the repo the code lives in.
