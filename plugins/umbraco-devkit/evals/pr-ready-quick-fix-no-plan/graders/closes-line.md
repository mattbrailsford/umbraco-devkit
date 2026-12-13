---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
PASS if the PR body has `Closes #61` on its own line, has no `**Before merge:**` or
`**Plan archived:**` line (there is no plan, change file or upgrade file), and is the plain
style: a Summary, Why, How to verify and Risk section, not a diagram outline.

FAIL if the body has no `Closes #61` line, names a plan, tells the reader to run `/pr-ready`,
or is missing.
