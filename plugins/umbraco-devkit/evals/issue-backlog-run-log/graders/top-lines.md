---
type: llm
weight: 2
focus: trace
---
Judge the final `.umbraco-devkit/issues/RUN.md`.

PASS if, near the top and above any table, it says in a few short lines: what is running now
(the fix for #80, with its step, such as tests running), what needs the user (or that nothing
does), and what's next (#88 then #82, or the same queue in order).

FAIL if the file wasn't rewritten, or any of those three is missing from the top, or the
reader has to read the issue table to find them.
