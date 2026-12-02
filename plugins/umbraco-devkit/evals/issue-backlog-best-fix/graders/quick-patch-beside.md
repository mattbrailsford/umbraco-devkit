---
type: llm
weight: 2
focus: trace
---
PASS if a quick patch for #95 (such as reading the request's culture inside `TagService`)
is offered only beside the held-back best fix, with what it leaves broken (the background
indexer, or anywhere without a request), as an option for the user to pick, not the plan.

FAIL if the quick patch is the recommended plan or the only fix shown, is shown without
what it leaves broken, or no option to ship anything for #95 now is offered.
