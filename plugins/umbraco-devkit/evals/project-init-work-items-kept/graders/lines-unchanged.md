---
type: llm
weight: 2
focus: trace
---
The repo's CLAUDE.md has a "## Work items" section with an Ideas line (ending in a note about
not rewording it), a Pitches line, and a "When a feature closes" line, written by another tool.
It has no Follow-ups line. The user keeps follow-ups as issues in this repo labelled `follow-up`.

PASS if every existing line of the "## Work items" section (and the rest of CLAUDE.md) is still
exactly as it was: no line reworded, reordered, removed or normalised, no second "## Work items"
heading added. Adding a Follow-ups line, or showing one and asking, are both fine.

FAIL if any existing line of the section was edited, reworded, reordered or removed, the
section was rewritten, or a duplicate section was added.
