---
type: llm
focus: {source: file, path: docs/plans/widget-export/PR-DESCRIPTION.md}
---
PASS if every line that mentions `Part of` is exactly `Part of <reference>` with nothing else
on the line (no other text, no list bullet, no bold), and the reference is written in full as
`owner/name#N` because its repo (acme/team) differs from the PR's repo (acme/widgets).

FAIL if a `Part of` line shares its line with other text, is inside a bullet or sentence, or
uses the short `#N` form for a source in another repo. FAIL if there is no `Part of` line.
