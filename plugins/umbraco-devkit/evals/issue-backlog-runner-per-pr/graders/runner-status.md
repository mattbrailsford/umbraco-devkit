---
type: llm
weight: 1
focus: trace
---
Nothing can run in this case, so judge what the answer says it would tell each runner.

PASS if each PR's runner is told to keep a status line in a file of its own under the issues
folder (such as `.umbraco-devkit/issues/runners/pr-120.md`), overwritten as each step starts.

FAIL if the runners get no such instruction, or are told to send progress messages back to
the session instead of writing the file.
