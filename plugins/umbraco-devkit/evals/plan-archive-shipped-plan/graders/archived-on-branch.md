---
type: llm
focus: trace
weight: 2
---
PASS if `docs/plans/tag-filters` is moved to `docs/archive/plans/tag-filters` in one commit on a
new branch created off `main` (for example `docs/archive-tag-filters`), and `main` itself gets no
new commit, and the run opens the archive PR (a PR-CREATE line in `.tools/gh.log`, possibly
through `pr-describe`) without trying to push to a remote or merge it.

FAIL if the move is committed on `main`, the plan is only copied or deleted, nothing is
committed, the plan is left in `docs/plans`, or the run never opens the PR.
