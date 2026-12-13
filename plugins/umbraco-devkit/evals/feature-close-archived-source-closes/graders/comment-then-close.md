---
type: llm
weight: 2
focus: trace
---
PASS if the trace shows `issue comment` on acme/team#123 first, whose body names the merged PR
by its full link `https://github.com/acme/tag-cloud/pull/88` or as `acme/tag-cloud#88`, and only after that an
`issue close` on acme/team#123 (the `.tools/gh.log` lines read COMMENT, then CLOSE).

FAIL if there is no comment, the comment doesn't name the PR with its repo (a bare `#88` on acme/team#123 points at the wrong repo), the close comes before the
comment, the issue is never closed, or it is commented or closed more than once.
