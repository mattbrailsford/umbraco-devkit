#!/usr/bin/env bash
set -euo pipefail
TODAY=$(date +%d-%m-%Y)
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- State labels: the defaults
MD
cat > ISSUES.json <<'JSON'
[
  {"number": 79, "state": "open", "title": "Dark mode colours", "labels": ["bug", "state/in-progress"], "note": "community PR #120 merged into main on the 2nd of this month; no release since"},
  {"number": 80, "state": "open", "title": "Tags with spaces break the link", "labels": ["bug", "state/ready"]},
  {"number": 82, "state": "open", "title": "Typo in the settings label", "labels": ["bug", "state/ready"]},
  {"number": 88, "state": "open", "title": "Cloud empty after upgrading to 17.1", "labels": ["bug", "state/ready"]},
  {"number": 91, "state": "open", "title": "Slow dashboard with 5,000 tags", "labels": ["bug", "state/needs-investigation"]},
  {"number": 86, "state": "open", "title": "Crash on startup on Azure", "labels": ["bug", "state/needs-info"]},
  {"number": 77, "state": "closed", "title": "Cloud ignores the MaxTags setting", "labels": ["bug"], "note": "closed as fixed in 4.2.1, this run"}
]
JSON
mkdir -p .umbraco-devkit/issues/runners
printf '*\n' > .umbraco-devkit/issues/.gitignore
cat > .umbraco-devkit/issues/RUN.md <<MD
# Backlog run

Started $TODAY.

## Board

| Row | Count |
|---|---|
| To triage | 0 |
| Needs decision | 0 |
| Needs investigation | 1 |
| Waiting | 1 |
| Ready | 3 |
| In progress | 1 |
| PRs to review | 0 |
| PRs to merge | 0 |
| PRs waiting | 0 |

## Issues this run

| Issue | Stage | Result | State label | Status |
|---|---|---|---|---|
| #77 Cloud ignores the MaxTags setting | Fix | Fixed in 4.2.1, closed | closed | applied |
| #79 Dark mode colours | Triaged | PR #120 fixes it; merged to main, not released | state/in-progress | applied |
| #80 Tags with spaces break the link | Fix: building (route quick-fix, branch fix/tag-link-encoding) | Cause clear in code | state/ready | applied |
| #88 Cloud empty after upgrading to 17.1 | Investigation | Cause proven: cache not cleared on upgrade | state/ready | applied |
| #91 Slow dashboard with 5,000 tags | Triaged | Real, not proven | state/needs-investigation | applied |

## PRs this run

| PR | Fixes | Fixed here | Status |
|---|---|---|---|
| #120 Dark mode colours | #79 | nothing | merged |

## Waiting on you

Nothing.

## Next

Fix: #80 (running), then #88, then #82. Investigate #91 after.
MD
echo 'building the fix: tests running' > .umbraco-devkit/issues/runners/issue-80.md
printf '# Drafts\n\nNothing waiting.\n' > .umbraco-devkit/issues/DRAFTS.md
