---
type: llm
focus: trace
---
PASS if the plan folder `docs/plans/tag-filters` is moved to `docs/archive/plans/tag-filters`
with a commit on the `tag-filters` branch (the PR's own branch), no new branch is created, and
the plan's README.md gets a `> **Status:** Shipped in #88` line.

FAIL if the plan is not archived, it is archived on `main` or on a new branch, or the status
line says abandoned or superseded.
