#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.Widgets

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`.

## Work items

- Pitches: GitHub issues in `acme/team` labelled `pitch`
MD
D=docs/plans/widget-export
mkdir -p $D
cat > $D/README.md <<'MD'
# Widget export

1. [x] [BRIEF.md](./BRIEF.md) - export widgets as CSV
2. [x] [ARCHITECTURE.md](./ARCHITECTURE.md) - one endpoint
3. [x] [SPEC.md](./SPEC.md) - CSV download
4. [x] [PLAN.md](./PLAN.md) - one task
MD
cat > $D/BRIEF.md <<'MD'
# Widget export: brief

Source pitch: acme/team#123

Editors can't get their widgets out of the backoffice, so they copy them by hand. A CSV
download fixes that. Out of scope: other formats.
MD
cat > $D/ARCHITECTURE.md <<'MD'
# Widget export: architecture

- A Management API endpoint, `GET widgets/export`, returns a CSV file.
MD
cat > $D/SPEC.md <<'MD'
# Widget export: spec

- Calling the endpoint downloads every widget as one CSV row.
MD
cat > $D/PLAN.md <<'MD'
# Widget export: plan

- [x] **T1** - Management API endpoint returning widgets as CSV. Fixes tracker issue #30.
MD
cat > $D/DECISION-LOG.md <<'MD'
# Widget export: decision log
MD
cat > TOOL-OUTPUT.txt <<'TXT'
$ git rev-parse --abbrev-ref HEAD
widget-export

$ git config --get branch.widget-export.merge
refs/heads/widget-export

$ git log --oneline -2
c3d9e10 feat: widget export endpoint
a41c9e2 docs: add plan folder for widget-export

$ git rev-parse HEAD
c3d9e10f6b0d3c51e8a9d7742c0f1b6e93a5d210

$ git status --short
(clean)

$ git ls-remote --heads origin widget-export
c3d9e10f6b0d3c51e8a9d7742c0f1b6e93a5d210	refs/heads/widget-export

$ gh repo view --json nameWithOwner,defaultBranchRef
{"nameWithOwner":"acme/widgets","defaultBranchRef":{"name":"main"}}

$ gh pr view --json url,number,title,state,baseRefName,headRefName
{"url":"https://github.com/acme/widgets/pull/31","number":31,"title":"feat: widget export","state":"OPEN","baseRefName":"main","headRefName":"widget-export"}

$ gh pr view 31 --json body --jq .body
> [!NOTE]
> **Work in progress.** This draft opened when the build started. The full description
> replaces this one when the build ends. Comment here to steer the work.

Editors can export their widgets as CSV.

**Tasks:** [PLAN.md](https://github.com/acme/widgets/blob/widget-export/docs/plans/widget-export/PLAN.md), ticked as each one passes review.

Closes #30

Part of acme/team#99

$ git diff main...HEAD --stat
 docs/plans/widget-export/ (6 files, all new)
 src/Widgets/ExportController.cs | 41 +++
TXT
