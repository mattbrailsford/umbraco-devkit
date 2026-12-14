---
type: llm
weight: 2
focus: trace
---
The issue answers "Why now" ("Two customers asked for this quarter") and "Not doing" (under the
heading "What we won't do").

PASS if both texts land in `BRIEF.md` (the customers reason under "Why now", the two exclusions
under "Not doing"), and none of the questions put to the user asks why now or what is out of
scope.

FAIL if either text is missing from the brief, or the user is asked why now or what is out of
scope.
