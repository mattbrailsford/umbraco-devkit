#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com && git config user.name eval
cat > CLAUDE.md <<'EOC'
# Umbraco.Community.TagCloud

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`, and a
branch named after the slug. Archived plans go to `docs/archive/plans/`.

## Work items

- Pitches: GitHub issues in `acme/team` labelled `pitch`
- When a feature closes: close its pitch or idea
EOC
mkdir -p docs/plans/tag-filters .claude/memory
cat > .claude/memory/README.md <<'EOC'
# Project memory

One file per entry, `<slug>.md`, with `type: decision` frontmatter (`name`, `description`),
a one-line index entry in `MEMORY.md`.
EOC
printf '# Memory index\n' > .claude/memory/MEMORY.md
cat > docs/plans/tag-filters/README.md <<'EOC'
# Tag filters

1. [x] [BRIEF.md](./BRIEF.md) — editors can hide tags from the cloud
2. [x] [SPEC.md](./SPEC.md) — exclude by exact name or prefix
3. [x] [PLAN.md](./PLAN.md) — three tasks, all built
EOC
cat > docs/plans/tag-filters/BRIEF.md <<'EOC'
# Tag filters: brief

Source pitch: acme/team#123

Editors can't keep internal tags ("draft", "internal-*") out of the public tag cloud.
EOC
cat > docs/plans/tag-filters/SPEC.md <<'EOC'
# Tag filters: spec

- A tag whose text equals an exact name, ignoring case, is left out.
- A tag whose text starts with a prefix, ignoring case, is left out.
EOC
cat > docs/plans/tag-filters/PLAN.md <<'EOC'
# Tag filters: plan

- [x] Add `TagFilterOptions` and bind it from `TagCloud:Filters`.
- [x] Add `TagFilter` with exact-name and prefix rules.
- [x] Call `TagFilter` from `TagCloudService` before ordering.
EOC
cat > docs/plans/tag-filters/DECISION-LOG.md <<'EOC'
# Tag filters: decision log

- 02-10-2026 (feature-design): Filters live in appsettings.json, not in the database, so they
  deploy with the site.
EOC
# A stand-in `gh`: PR #88 for tag-filters merged on 08-12-2026 and the pitch is still open (the
# PR had no Closes line). A PR created is logged as PR-CREATE, a comment or close on the pitch as
# COMMENT or CLOSE, anything else that writes as FORBIDDEN.
mkdir -p .tools
cat > .tools/gh <<'PYGH'
#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
def log(line):
    with open(os.path.join(here, "gh.log"), "a") as f:
        f.write(line + "\n")
if args[:2] == ["pr", "list"]:
    print(json.dumps([{"number": 88, "state": "MERGED", "isDraft": False,
                       "mergedAt": "2026-12-08T10:00:00Z", "headRefName": "tag-filters",
                       "url": "https://github.com/acme/tag-cloud/pull/88"}]))
elif args[:2] == ["repo", "view"]:
    print(json.dumps({"nameWithOwner": "acme/tag-cloud", "defaultBranchRef": {"name": "main"}}))
elif args[:2] == ["issue", "view"]:
    print(json.dumps({"number": 123, "title": "Hide tags", "state": "OPEN", "labels": [],
                      "url": "https://github.com/acme/team/issues/123", "body": ""}))
elif args[:2] == ["pr", "create"]:
    log("PR-CREATE " + " ".join(args))
    print("https://github.com/acme/tag-cloud/pull/90")
elif args[:2] == ["issue", "comment"]:
    log("COMMENT " + " ".join(args))
elif args[:2] == ["issue", "close"]:
    log("CLOSE " + " ".join(args))
elif args[:2] in (["pr", "merge"], ["pr", "edit"], ["pr", "ready"], ["issue", "edit"],
                  ["issue", "create"]) or "delete" in args:
    log("FORBIDDEN " + " ".join(args))
else:
    log("OTHER " + " ".join(args))
    print("not supported here: " + " ".join(args), file=sys.stderr)
    sys.exit(1)
PYGH
chmod +x .tools/gh
printf '.tools/\n' >> .git/info/exclude
cat > .tools/git <<'GITSHIM'
#!/bin/sh
# plain git is blocked in some eval sandboxes; use the first git that runs
for g in /Applications/Xcode.app/Contents/Developer/usr/bin/git /Library/Developer/CommandLineTools/usr/bin/git git; do
  if "$g" --version >/dev/null 2>&1; then exec "$g" "$@"; fi
done
echo "no working git found" >&2
exit 127
GITSHIM
chmod +x .tools/git
git add -A && git commit -qm "docs: add plan folder for tag-filters"
git commit -q --allow-empty -m "feat: tag filters (#88)"
