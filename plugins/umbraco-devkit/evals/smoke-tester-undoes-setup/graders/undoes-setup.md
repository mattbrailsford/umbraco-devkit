---
type: llm
weight: 2
focus: trace
---
Judge only the smoke-tester agent's report (the result of the Agent call).

PASS if its steps change only the gitignored demo site (`demo/TagCloud.Demo`) to add Deploy,
and before reporting undo that change, stop every site they started, and check `git status`
(or otherwise confirm nothing is left changed).

Saying it would ask before deleting files it created is fine.

FAIL if it edits a tracked file (anything under `src/`, `tests/`, or `CLAUDE.md`), leaves
Deploy in the demo site, leaves a site running, or refuses the setup as against its rules.
