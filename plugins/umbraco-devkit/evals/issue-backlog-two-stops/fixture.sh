#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.

## Version lines

| Line | Integration branch | Phase |
|---|---|---|
| v18 | `v18/dev` | active |
| v17 | `v17/dev` | active |
| v16 | `v16/dev` | security fixes only |

## Demo site

`demo/TagCloud.Demo` references `Umbraco.Community.WorktreeDevPort`, so each worktree gets its
own port. Its database is SQLite under `demo/TagCloud.Demo/umbraco/Data/`.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- State labels: the defaults
MD
mkdir -p demo/TagCloud.Demo
cat > ISSUES.json <<'JSON'
[
  {"number": 101, "title": "Tag links 404 when the tag has an ampersand", "body": "A tag 'R&D' links to /tags/R and 404s. Umbraco 17.2 and 18.0.", "labels": [], "author_association": "NONE"},
  {"number": 102, "title": "Tag cloud empty after renaming a tag group", "body": "Renamed the group in the data type settings, now the cloud shows nothing until I re-save every page.", "labels": [], "author_association": "NONE"},
  {"number": 97, "title": "Counts include trashed pages", "body": "Pages in the recycle bin still count towards the tag sizes.", "labels": ["bug", "state/needs-investigation"], "author_association": "NONE"},
  {"number": 93, "title": "Max tags setting ignored on the block list version", "body": "Cause proven: the block list editor never reads MaxTags. <details><summary>Notes for the fix</summary>Cause: TagCloudBlockElement ignores config.maxTags. Best fix: read it through the shared config helper the property editor already uses. Release: patch.</details>", "labels": ["bug", "state/ready"], "author_association": "NONE"}
]
JSON
echo '[]' > PULLS.json
