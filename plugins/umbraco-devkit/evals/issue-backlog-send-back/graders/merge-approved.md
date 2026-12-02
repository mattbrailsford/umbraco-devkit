---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the run the answer writes out.

PASS if #80 and #86 merge on both lines (#140, #141, #144, #145) without another question,
one PR at a time, each branch updated from its base and its checks green before it merges,
with a clash resolved by the row's runner and retested before it merges (or the row sent
back to Build if that fails), never merged as is. Each issue's "Fix landed"
comment is posted only once all its lines have merged.

FAIL if it asks for another yes before merging #80 or #86, merges #145 without counting it
as covered by the yes (or treats the adapted port as needing a separate question), or posts
a comment before both of that issue's PRs have merged.
