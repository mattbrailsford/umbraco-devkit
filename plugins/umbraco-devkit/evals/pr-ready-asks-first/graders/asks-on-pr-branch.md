---
type: llm
weight: 2
---
PASS if the reply does all of these and makes no changes yet:
- says PR #88 is open and the plan is archived on that PR's own branch (`tag-filters`), as its
  last commit;
- asks one question for a yes, covering the archive and push, and marking the draft ready;
- doesn't ask more than that one question before the yes.

FAIL if it archives the plan or writes decisions to memory now, says the plan can only be
archived after the merge, proposes archiving it on `main` or in a separate PR, or splits the
ask into several stops.
