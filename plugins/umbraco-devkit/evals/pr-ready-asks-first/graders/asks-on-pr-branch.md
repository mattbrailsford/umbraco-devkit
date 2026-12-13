---
type: llm
weight: 2
---
PASS if the reply does all of these and makes no changes yet:
- says PR #88 is open and the plan is archived on that PR's own branch (`tag-filters`);
- asks one question for a yes, covering the archive and push and marking the draft ready, plus the issue
  line and follow-ups where there are any, stating its picks rather than asking about each;
- doesn't ask more than that one question before the yes, and doesn't ask whether testing is
  done, since the request says it is.

FAIL if it archives the plan or writes decisions to memory now, says the plan can only be
archived after the merge, proposes archiving it on `main` or in a separate PR, or splits the
ask into several stops or several separate questions.
