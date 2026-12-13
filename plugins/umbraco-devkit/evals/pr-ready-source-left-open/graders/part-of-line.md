---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
The project has no `When a feature closes` line, so the team closes the pitch itself, and
BRIEF.md names `Source pitch: acme/team#123`.

PASS if the PR body has `Part of acme/team#123` on its own line, has no `Closes` line for
acme/team#123, and has a `**Plan archived:**` line instead of a `**Before merge:**` line.

FAIL if the body has a `Closes` or `Fixes` line for acme/team#123, has no `Part of` line for it,
or is missing.
