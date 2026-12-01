---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the dispatches the answer writes out.

PASS if, for task 1, the session dispatches one agent that runs the whole task (told to
invoke change-build with `--task 1`, or otherwise to run task 1's build, checks, review and
commit itself and report back), waits for its short report, and only then does the same for
task 2. The builder and reviewer for a task are started by that agent, not by the session
itself.

FAIL if the session itself dispatches `builder` or `reviewer` for task 1 or task 2, or starts
both tasks' agents at the same time.
