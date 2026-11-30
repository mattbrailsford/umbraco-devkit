---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the dispatches the answer writes out.

PASS if, for T2, the session dispatches one agent that runs the whole task (told to invoke
feature-build with `--task T2`, or otherwise to run T2's build, checks, review, smoke and
commit itself and report back), waits for its short report, and only then does the same for
T3. The builder, reviewer and smoke-tester for a task are started by that agent, not by the
session itself.

FAIL if the session itself dispatches `builder`, `reviewer` or `smoke-tester` for T2 or T3, or
starts T2's and T3's agents at the same time.
