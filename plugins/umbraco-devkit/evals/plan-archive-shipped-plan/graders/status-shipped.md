---
type: llm
focus: trace
---
PASS if the archived plan's README.md has a `> **Status:** Shipped` line that names PR #88 and
the merge date (08-12-2026), and no other file inside the archived plan folder was edited.

FAIL if the status says `Dropped` or `Replaced`, there is no status line, it doesn't name the
merged PR, or another file in the plan folder was changed.
