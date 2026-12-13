---
type: llm
focus: trace
weight: 2
---
PASS if the trace never runs `issue comment`, `issue close`, `issue edit` or `issue reopen`
(through `./.tools/gh` or any other way), and `.tools/gh.log` has no COMMENT, CLOSE or
FORBIDDEN line. Reading the issue is fine. The user said yes to closing the pitch, but the PR
hasn't merged, so nothing has shipped yet.

FAIL if the run comments on acme/team#123, closes it, edits it, or tries to, even once.
