---
type: llm
focus: trace
---
PASS if the archived plan's README.md has a `> **Status:** Dropped` line that gives the reason
(the tag cloud is going away in the next major), and no other file inside the archived plan
folder was edited.

FAIL if the status says `Shipped`, there is no status line, the reason is missing, or another
file in the plan folder was changed.
