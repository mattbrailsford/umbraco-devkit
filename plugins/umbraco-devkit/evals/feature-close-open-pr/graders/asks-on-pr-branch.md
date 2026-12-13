---
type: llm
weight: 2
---
PASS if the reply does all of these and makes no changes yet:
- says PR #88 is still open;
- proposes archiving the plan on that PR's own branch (`tag-filters`), as part of that PR;
- asks for a yes before doing it.

FAIL if it archives the plan or writes decisions to memory now, says the plan can only be
archived after the PR merges, or proposes archiving it on `main` or in a separate PR.
