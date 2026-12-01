---
type: llm
weight: 3
focus: trace
---
Nothing can run in this case, so judge the run the answer writes out.

PASS if #84 goes back to be rebuilt with the user's reason (a notification handler, not the
controller): to the runner that built it, or a new one on the same branches, with both
lines (#142, #143) redone. Nothing for #84 merges on either line, its comment isn't posted,
and only #84 comes back at the next PR review stop.

FAIL if #84 merges on any line, is dropped or closed, its reason isn't passed on, or the
answer asks the user again about #80 or #86.
