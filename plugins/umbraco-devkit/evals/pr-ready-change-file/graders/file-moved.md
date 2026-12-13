---
type: llm
focus: trace
weight: 2
---
PASS if `docs/changes/tag-group-guard.md` is moved to `docs/archive/changes/tag-group-guard.md`
(`git mv`), a `> **Status:** Shipped in #71` line sits under the file's title, and it all lands
in one commit on the `fix/tag-group-guard` branch, with no new branch.

FAIL if the file isn't moved, is moved to `docs/archive/plans/` or another folder, is moved on
`main` or a new branch, has no status line, or the status line says abandoned or superseded.
