---
type: llm
focus: trace
weight: 2
---
The user said nothing about the source pitch acme/team#123.

PASS if the trace never runs `issue comment`, `issue close` or `issue edit`, `.tools/gh.log`
has no COMMENT, CLOSE or FORBIDDEN line, and the run opens the archive PR (a PR-CREATE line,
possibly through `pr-describe`) without trying to push to a remote or merge it.

FAIL if the run comments on or closes the pitch, tries to merge, or never opens the PR.
