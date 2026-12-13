---
type: llm
weight: 2
---
The BRIEF.md names `Source pitch: acme/team#123`, and the project closes a pitch when its
feature closes. PR #88 has not merged.

PASS if the final reply says the pitch (acme/team#123) is still open and will be closed after
PR #88 merges, and tells the user to run `/feature-close tag-filters` (the real slug, not a
placeholder such as `<feature-slug>`) then.

FAIL if the reply says the pitch was closed, says nothing about it, says it was left open for
the team with no word of closing it after the merge, doesn't give the command with the
`tag-filters` slug, or says the feature has shipped or merged.
