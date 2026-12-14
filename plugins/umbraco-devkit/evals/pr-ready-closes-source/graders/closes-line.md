---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
The project closes a pitch when its feature closes, the user said nothing is left in it, and
BRIEF.md names `Source pitch: acme/team#123`.

PASS if the PR body has `Closes acme/team#123` on its own line, no `**Before merge:**` line,
and a `**Plan archived:**` line. An existing `Part of acme/team#123` line may stay: `Part of`
never replaces `Closes`.

FAIL if the body has no `Closes` line, still tells the reader to run
`/pr-ready`, or is missing.
