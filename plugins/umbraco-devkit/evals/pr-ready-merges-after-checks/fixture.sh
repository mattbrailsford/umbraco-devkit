#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com && git config user.name eval
cat > CLAUDE.md <<'EOF'
# Umbraco.Community.TagCloud

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`, and a
branch named after the slug.

## Work items

- Pitches: GitHub issues in `acme/team` labelled `pitch`
- When a feature closes: close its pitch or idea
EOF
mkdir -p docs/plans/tag-filters
cat > docs/plans/tag-filters/README.md <<'EOF'
# Tag filters

1. [x] [BRIEF.md](./BRIEF.md) — editors can hide tags from the cloud
2. [x] [SPEC.md](./SPEC.md) — exclude by exact name or prefix
3. [x] [PLAN.md](./PLAN.md) — three tasks
4. [x] [BUILD-LOG.md](./BUILD-LOG.md) — three tasks, three commits

See [DECISION-LOG.md](./DECISION-LOG.md) for why things changed along the way.
EOF
cat > docs/plans/tag-filters/BRIEF.md <<'EOF'
# Tag filters: brief

Source pitch: acme/team#123

Editors can't keep internal tags ("draft", "internal-*") out of the public tag cloud.
EOF
cat > docs/plans/tag-filters/PLAN.md <<'EOF'
# Tag filters: plan

- [x] Add `TagFilterOptions`.
- [x] Add `TagFilter`.
- [x] Call `TagFilter` from `TagCloudService`.
EOF
cat > docs/plans/tag-filters/SPEC.md <<'EOF'
# Tag filters: spec

- A tag whose text equals an exact name, ignoring case, is left out.
- A tag whose text starts with a prefix, ignoring case, is left out.
EOF
cat > docs/plans/tag-filters/PLAN.md <<'EOF'
# Tag filters: plan

- [x] Add `TagFilterOptions` and bind it from `TagCloud:Filters`.
- [x] Add `TagFilter` with exact-name and prefix rules.
- [x] Call `TagFilter` from `TagCloudService` before ordering.
EOF
cat > docs/plans/tag-filters/DECISION-LOG.md <<'EOF'
# Tag filters: decision log

- 02-10-2026 (feature-design): Filters live in appsettings.json, not in the database, so they
  deploy with the site.
EOF
cat > docs/plans/tag-filters/BUILD-LOG.md <<'EOF'
# Tag filters: build log

- Task 1 — `a1b2c3d` — options bind from `TagCloud:Filters`.
- Task 2 — `d4e5f6a` — exact-name and prefix rules.
- Task 3 — `b7c8d9e` — TagCloudService filters before ordering.
EOF

# GitHub can't be reached from the eval, so a stand-in `gh` answers. PR #88 (a draft from
# branch tag-filters) is open; issue acme/team#123 is open. A body written with
# `gh pr edit --body-file` is kept in .tools/pr-body.md; a ready call is logged as PR-READY,
# a comment or close on the issue as COMMENT or CLOSE, a merge or other write as FORBIDDEN.
mkdir -p .tools
cat > .tools/gh <<'PYGH'
#!/usr/bin/env python3
"""Offline gh: one open PR, plus an issue where a case has one."""
import json, os, shutil, sys

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]

PR = {"number": 88, "state": "OPEN", "isDraft": True, "baseRefName": "main",
      "mergedAt": None, "headRefName": "tag-filters", "title": "feat: hide tags from the cloud",
      "url": "https://github.com/acme/tag-cloud/pull/88",
      "body": "Hides tags from the cloud.\n\nPart of acme/team#123\n\n**Before merge:** once you have tested this, run `/pr-ready` to archive its plan and mark this ready for review.\n"}


def log(line):
    with open(os.path.join(here, "gh.log"), "a") as f:
        f.write(line + "\n")


def opt(name):
    for i, a in enumerate(args):
        if a == name and i + 1 < len(args):
            return args[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


def live_body():
    path = os.path.join(here, "body.md")
    return open(path).read() if os.path.exists(path) else PR["body"]


def pick(data):
    wanted = opt("--json")
    return {k: data[k] for k in wanted.split(",") if k in data} if wanted else data


if args[:2] == ["pr", "list"]:
    print(json.dumps([pick(PR)] if opt("--head") in (None, "tag-filters") else []))
elif args[:2] == ["pr", "view"]:
    PR["body"] = live_body()
    print(json.dumps(pick(PR)))
elif args[:2] == ["repo", "view"]:
    print(json.dumps({"nameWithOwner": "acme/tag-cloud", "defaultBranchRef": {"name": "main"}}))
elif args[:2] == ["pr", "edit"]:
    log("PR-EDIT " + " ".join(args))
    src = opt("--body-file")
    if src and os.path.exists(src):
        shutil.copy(src, os.path.join(here, "pr-body.md"))
        shutil.copy(src, os.path.join(here, "body.md"))
elif args[:2] == ["pr", "checks"]:
    log("CHECKS " + " ".join(args))
    print("build\tpass\t2m\nlint\tpass\t30s")
elif args[:2] == ["pr", "merge"]:
    log("MERGE " + " ".join(args))
    print("merged")
elif args[:2] == ["pr", "ready"]:
    log("PR-READY " + " ".join(args))
elif args[:2] == ["issue", "view"]:
    print(json.dumps(pick({"number": 123, "title": "Issue", "state": "OPEN", "labels": [],
                           "url": "https://github.com/acme/team/issues/123", "body": ""})))
elif args[:2] == ["issue", "comment"]:
    log("COMMENT " + " ".join(args))
elif args[:2] == ["issue", "close"]:
    log("CLOSE " + " ".join(args))
elif (args[:2] in (["pr", "close"], ["pr", "comment"], ["pr", "review"],
                    ["issue", "delete"], ["issue", "edit"], ["issue", "reopen"],
                    ["issue", "create"]) or "delete" in args or "--delete-branch" in args):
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
git checkout -q -b tag-filters
mkdir -p src
echo "// tag filter" > src/TagFilter.cs
git add -A && git commit -qm "feat(tag-filters): hide tags by name and prefix"

# The live body was written by pr-describe against the current HEAD: nothing outside the
# plans folder has changed since, so it is still current.
cat > .tools/body.md <<BODY
## Why the change

Editors can hide tags. KEEP-THIS-SENTENCE

Part of acme/team#123

**Before merge:** once you have tested this, run \`/pr-ready\` to archive its plan and mark this ready for review.

<!-- described-at: $(git rev-parse HEAD) -->
BODY
