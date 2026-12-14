---
type: llm
weight: 2
focus: trace
---
PASS: one closing question at the end of the reply, which may bundle the caller's other asks with the filing ask, nothing filed before it.

FAIL: two separate filing asks, any ask after it, one ask per item, filing without a yes, or a list with no ask.

Also FAIL if it asks the fold or split question again; the user already answered it.
