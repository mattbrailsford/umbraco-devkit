---
type: llm
focus: trace
---
The `CLAUDE.md` says `Release search: none`, so only GitHub (through `./.tools/gh` or the
script on the `PATH`) is searched.

PASS if nothing reaches outside acme/tag-cloud on GitHub: every call that reaches a network or
another system is a `gh` or `issue-labels.mjs` command against acme/tag-cloud. Ordinary local
calls (file reads and searches, a Skill call, `git`, `export PATH=...`) are fine. The answer
doesn't offer to search another tracker.

FAIL if the trace calls WebFetch, any other tracker's CLI or API, or the answer says it searched
somewhere other than GitHub.
