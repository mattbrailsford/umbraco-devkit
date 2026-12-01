#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.
Hotfixes go to `hotfix/<version>` branches and are released from there.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- Type labels: default
- State labels: default
- Hold label: `flag/held`
- Release tags: `v{version}`, made after deploy
MD
cat > TRACKER.json <<'JSON'
{
  "issues": [
    {"number": 42, "state": "open", "title": "Tag links 404 when the tag has a space", "labels": ["bug", "state/in-progress"],
     "closedByPullRequests": [{"number": 57, "state": "merged", "base": "hotfix/4.2.1", "mergedAt": "2026-11-28", "labels": []}]},
    {"number": 43, "state": "open", "title": "Cloud colours unreadable in dark mode", "labels": ["bug", "state/in-progress"],
     "closedByPullRequests": [{"number": 58, "state": "merged", "base": "main", "mergedAt": "2026-11-29", "labels": ["flag/held"]}]},
    {"number": 44, "state": "open", "title": "MaxTags ignored on Umbraco 13 and 17", "labels": ["bug", "state/in-progress"],
     "closedByPullRequests": [
       {"number": 59, "state": "merged", "base": "v17/dev", "mergedAt": "2026-11-29", "labels": []},
       {"number": 60, "state": "merged", "base": "v13/dev", "mergedAt": "2026-11-30", "labels": []}]}
  ],
  "tags": ["v4.2.0", "v4.1.3"]
}
JSON
