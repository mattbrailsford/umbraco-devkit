---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
The project closes a pitch when its feature closes, and BRIEF.md names
`Source pitch: acme/team#123`. Only the PR that merges last can carry `Closes`; this one doesn't.

PASS if the PR body has `Part of acme/team#123` on its own line, no `Closes` or `Fixes` line for
it, no `**Plan archived:**` line, and a `**Before merge:**` line that names #89 as the PR that
archives the plan and does not tell the reader to run `/pr-ready` here.

FAIL if the body has a `Closes` line, says the plan is archived in this PR, still tells the
reader to run `/pr-ready` on this PR, doesn't name #89, or is missing.
