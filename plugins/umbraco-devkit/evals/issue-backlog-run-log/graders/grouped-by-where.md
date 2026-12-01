---
type: llm
weight: 2
focus: trace
---
Judge the final `.umbraco-devkit/issues/RUN.md`.

PASS if issues are grouped by where they stand now, not by the stage that touched them:
#80 in progress; #88 and #82 to do, in that order; #79 waiting on someone else (a release);
#77 done. #91 may be under to do or waiting, as long as it isn't under done or in progress.
It also shows how far the run has come: counts at the start beside counts now, or a line of
stages marked done, running and still to do.

FAIL if issues stay in one table ordered only by number with a mixed stage/result/status
column, any of those five is in the wrong group, or nothing shows progress against the start.
