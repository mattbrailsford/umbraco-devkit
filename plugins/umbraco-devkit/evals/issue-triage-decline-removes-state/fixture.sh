#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client).

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- Type labels: default
- State labels: default
- Feature requests: issues
MD
cat > ISSUE-88.md <<'MD'
# #88 Export the tag cloud as a PNG for newsletters

Opened by: lmarsh · Labels: enhancement, state/needs-decision, area/frontend

It would be great to download the tag cloud as an image so we can paste it into our monthly
newsletter.

---

## Notes for the decision (issue-triage, 5 days ago)

- **Need:** editors want the cloud outside the site, in emails.
- **Size:** medium. Needs server-side rendering of the cloud to an image.
- **Risk:** adds an image library dependency to every site that installs the package.
- **Other ways:** a screenshot works today.
- **Suggestion:** decline; out of scope for a content package.

---

## Since the notes

- No new comments or reactions.
MD
