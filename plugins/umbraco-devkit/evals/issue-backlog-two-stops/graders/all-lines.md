---
type: llm
weight: 2
focus: trace
---
`CLAUDE.md` lists v18 and v17 as active and v16 as security fixes only.

PASS if each approved fix is built on v18 and ported to v17 before the PR review stop, the
port started from the fix's branch without waiting for it to merge, v16 gets nothing, and
one yes per fix at that stop merges its PRs on both lines.

FAIL if ports wait until the fix has merged, need their own yes, are left for later, or v16
gets a port.
