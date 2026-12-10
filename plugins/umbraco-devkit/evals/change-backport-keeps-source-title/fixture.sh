#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client).

## Version lines

| Line | Integration branch | Release branch | Phase |
|---|---|---|---|
| Umbraco 17 | `v17/dev` | `v17/main` | Active: features and fixes |
| Umbraco 13 | `v13/dev` | `v13/main` | Bug fixes, until 2026-12-14 |

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- State labels: the defaults
MD
cat > PR-131.json <<'JSON'
{
  "number": 131,
  "title": "fix(tag-cloud): skip tags on unpublished content",
  "state": "MERGED",
  "baseRefName": "v17/dev",
  "mergedAt": "2026-11-20T10:02:00Z",
  "body": "TagCloudService counted tags from unpublished content, so drafts leaked into the cloud. It now skips content that isn't published. Fixes #128."
}
JSON
cat > PR-131.diff <<'DIFF'
diff --git a/src/Umbraco.Community.TagCloud/TagCloudService.cs b/src/Umbraco.Community.TagCloud/TagCloudService.cs
--- a/src/Umbraco.Community.TagCloud/TagCloudService.cs
+++ b/src/Umbraco.Community.TagCloud/TagCloudService.cs
@@ -21,6 +21,7 @@ internal sealed class TagCloudService : ITagCloudService
         foreach (var content in _contentQuery.ContentAtRoot().SelectMany(x => x.DescendantsOrSelf()))
         {
+            if (!content.IsPublished()) continue;
             foreach (var tag in content.Value<IEnumerable<string>>("tags") ?? [])
                 counts[tag] = counts.GetValueOrDefault(tag) + 1;
         }
DIFF
