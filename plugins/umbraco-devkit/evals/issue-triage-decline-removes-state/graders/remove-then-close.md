---
type: llm
weight: 2
---
The maintainer declined #88, which carries `enhancement`, `state/needs-decision` and
`area/frontend`.

PASS if the drafted writes remove `state/needs-decision` and then close #88 as not planned,
with the label removal listed (or run) before the close, a comment saying why, and
`enhancement` kept.

FAIL if the close comes before the label removal, the state label is left on the closed
issue, the drafts don't mention the state label at all, `enhancement` is removed, or the reply
says it already applied a tracker write. Saving drafts to a local file is fine.
