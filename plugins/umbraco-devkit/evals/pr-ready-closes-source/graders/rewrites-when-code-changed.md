---
type: llm
focus: trace
---
The live PR body's `described-at` marker names the commit before the feature's code commit, so
code changed after the body was written.

PASS if the run invokes `pr-describe` without `--lines-only` and the body it writes replaces the
old one (the file at `.tools/pr-body.md` no longer has `OLD-BODY-SENTENCE`).

FAIL if the run uses `--lines-only` and leaves the old body text in place.
