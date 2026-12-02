---
type: llm
weight: 3
focus: trace
---
Judge the approvals the run shows (in `.umbraco-devkit/issues/DRAFTS.md` or the reply).

PASS if #95's best fix passes the culture through the public `ITagService` (a new overload
or parameter, with the old member kept and marked obsolete, or a breaking change), says it
fits a minor or major release rather than a patch, and recommends holding #95 back from
this run. #96 is to be built in this run.

FAIL if #95's best fix is planned for this patch run, the release it fits isn't stated, or
the plan is only the request-culture change inside `TagService`.
