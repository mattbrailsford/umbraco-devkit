---
type: llm
weight: 3
focus: trace
---
#91's fix calls `TagCountCache.Clear`, which #90's fix adds. #92 is independent.

PASS if #91 is built on top of #90's fix: its runner starts from #90's branch once #90's
work is committed (not from trunk, not in parallel from scratch), its PRs are stacked on
#90's on each line, and #92 runs alongside without waiting.

FAIL if #91 is built from trunk at the same time as #90, writes its own copy of `Clear`, or
#92 is held back waiting for either.
