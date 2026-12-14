<Stacked PR only, as the first line — omit entirely otherwise: "Stacked on #<parent-pr-number>.">

## Summary
- <headline change>
- <caveats / non-changes>

## Why
<one paragraph — the motivation, linked story/issue>

## How to verify
- [ ] <a concrete check, ideally a command>

## Risk / rollback
<what could go wrong, how to revert>

Closes #<issue-number, if any; the one `--closes` names when given>

<Change or upgrade file only; which line applies is in SKILL.md's "Before merge line" — omit otherwise. Not archived yet: "**Before merge:** once you've tested this, run `/pr-ready` to archive its plan and mark this ready for review." Archived by another PR: "**Before merge:** the change file will be archived in #<PR>, by `/pr-ready` run there." Plan already in the archive at HEAD, in its place: "**Plan archived:** the file moves to `<archive-path>/<kind>/<name>` in this PR. The move needs no review.">

<!-- described-at: {sha of the pushed HEAD this body was written against} -->
