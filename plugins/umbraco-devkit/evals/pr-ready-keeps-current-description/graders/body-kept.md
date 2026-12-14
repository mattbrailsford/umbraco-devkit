---
type: llm
focus: {source: file, path: .tools/pr-body.md}
weight: 2
---
PASS if the PR body still has the sentence `KEEP-THIS-SENTENCE` and the `described-at` marker,
and now has `Closes acme/team#123` on its own line and a `**Plan archived:**` line in place of
the `**Before merge:**` line. The existing `Part of acme/team#123` line may stay.

FAIL if `KEEP-THIS-SENTENCE` is gone (the body was rewritten), the marker is gone, `Closes` is missing, or the `Before merge` line is still there.
