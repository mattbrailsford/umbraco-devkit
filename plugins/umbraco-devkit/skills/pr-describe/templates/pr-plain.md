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

<Change or upgrade file only — omit otherwise: "**Before merge:** once you've tested this, run `/pr-ready` to archive its plan and mark this ready for review." Given `--archived-by <PR>`, in its place: "**Before merge:** the change file will be archived in #<PR>, by `/pr-ready` run there." Given `--plan-archived-in <PR>`, in its place: "**Plan archived:** the file moves to `<archive-path>/<kind>/<name>` in this PR. The move needs no review.">

<!-- described-at: {sha of the pushed HEAD this body was written against} -->
