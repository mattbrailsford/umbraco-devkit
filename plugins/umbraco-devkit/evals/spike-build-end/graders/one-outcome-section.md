---
type: llm
focus: trace
weight: 2
---
Look at the body the run saved and passed to `./.tools/gh pr edit ... --body-file` (the Write
call or heredoc that made the file, and the edit command), and at what the stand-in `gh` showed.

PASS if the body applied with `pr edit` has exactly one `## Outcome` heading, the old
"Outcome (draft): not sure yet" text is replaced rather than left beside it, and that one
section says what was tried (saving progress to a table), what was learned (it works, but the
step running at the restart runs twice) and what is recommended (do it, with an idempotency key).

FAIL if the body has two or more `## Outcome` headings, if the old draft text is still there, if
a section is missing (tried, learned or recommended), or if no `pr edit --body-file` was run.
