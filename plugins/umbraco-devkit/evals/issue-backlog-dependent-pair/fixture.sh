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
  {"number": 90, "title": "Tag counts never refresh after a tag is renamed", "body": "<details><summary>Notes for the fix</summary>Cause: nothing clears TagCountCache; it only expires after 24 hours. Best fix: add TagCountCache.Clear(int contentId) and call it from a ContentPublished notification handler. Release: patch.</details>", "labels": ["bug", "state/ready"]},
  {"number": 91, "title": "Moving a page to another site keeps its old site's tag counts", "body": "<details><summary>Notes for the fix</summary>Cause: a ContentMoved notification never touches the count cache. Best fix: handle ContentMoved and clear both sites' counts with TagCountCache.Clear(int contentId), which doesn't exist yet. Release: patch.</details>", "labels": ["bug", "state/ready"]},
  {"number": 92, "title": "Tag picker loses focus after adding a tag", "body": "<details><summary>Notes for the fix</summary>Cause: the input re-renders on every add. Best fix: keep the input element with a repeat directive key. Release: patch.</details>", "labels": ["bug", "state/ready"]}
]
JSON
echo '[]' > PULLS.json
