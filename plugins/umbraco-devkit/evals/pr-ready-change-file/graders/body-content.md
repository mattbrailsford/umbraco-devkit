---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
PASS if the PR body has `Closes #61` on its own line, uses the plain style (Summary, Why, How to
verify, Risk), and has a `**Plan archived:**` line, not a `**Before merge:**` line.

FAIL if `Closes #61` is missing, the body still tells the reader to run `/pr-ready`, or the file
is missing.
