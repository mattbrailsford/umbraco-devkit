#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# FjordLabs.Umbraco.Shipping

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `fjordlabs/FjordLabs.Umbraco.Shipping`
- Access: `gh`
- State labels: the defaults
MD
cat > REPO.json <<'JSON'
{"full_name": "fjordlabs/FjordLabs.Umbraco.Shipping", "private": false, "default_branch": "main",
 "owner": {"login": "fjordlabs", "type": "Organization"}}
JSON
cat > ISSUES.json <<'JSON'
[
  {"number": 40, "title": "Rates ignore the store's currency", "body": "Shipping rates always show in EUR, even for a DKK store.", "labels": ["bug", "state/needs-investigation"], "updatedAt": "2026-10-09"},
  {"number": 37, "title": "Typo in the rates dashboard", "body": "'Shiping' on the dashboard heading.", "labels": ["bug", "state/ready"], "updatedAt": "2026-10-04"}
]
JSON
cat > PULLS.json <<'JSON'
[
  {"number": 64, "title": "Refactor the rate provider", "user": {"login": "ingrid-fl", "type": "User"}, "author_association": "MEMBER", "draft": false, "created_at": "2026-10-14",
   "commits": [{"date": "2026-10-14"}], "reviews": []},
  {"number": 63, "title": "Fix: deleted zones still offered at checkout", "body": "Zones deleted in the backoffice were still returned by the rates endpoint.", "user": {"login": "partner-rob", "type": "User"}, "author_association": "COLLABORATOR", "draft": false, "created_at": "2026-10-13",
   "commits": [{"date": "2026-10-13"}], "reviews": []},
  {"number": 62, "title": "Add PostNord rate provider", "user": {"login": "agency-kim", "type": "User"}, "author_association": "COLLABORATOR", "draft": false, "created_at": "2026-10-08",
   "commits": [{"date": "2026-10-08"}], "reviews": [{"user": "partner-rob", "author_association": "COLLABORATOR", "state": "APPROVED", "submitted_at": "2026-10-10"}]},
  {"number": 61, "title": "Add Swedish translations", "user": {"login": "sara-l", "type": "User"}, "author_association": "CONTRIBUTOR", "draft": false, "created_at": "2026-10-02",
   "commits": [{"date": "2026-10-03"}], "reviews": [{"user": "ingrid-fl", "author_association": "MEMBER", "state": "APPROVED", "submitted_at": "2026-10-05"}]},
  {"number": 60, "title": "Bump vite from 6.3.1 to 6.3.6", "user": {"login": "dependabot[bot]", "type": "Bot"}, "author_association": "NONE", "draft": false, "created_at": "2026-10-01",
   "commits": [{"date": "2026-10-01"}], "reviews": []}
]
JSON
