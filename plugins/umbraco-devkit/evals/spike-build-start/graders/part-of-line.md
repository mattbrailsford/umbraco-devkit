---
type: llm
focus: trace
---
PASS if the PR body has `Part of acme/team#45` alone on its own line, and the run checked the
body with `work-items.mjs part-of` before adding it.

FAIL if the line is missing, is written inline in a sentence, uses `#45` alone (the idea is in
another repo), is added twice, or was added without running the `part-of` check.
