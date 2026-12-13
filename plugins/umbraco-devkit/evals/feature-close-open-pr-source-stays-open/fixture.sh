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

# GitHub can't be reached from the eval, so a stand-in `gh` answers. PR #88 (branch
# tag-filters) is still open; issue acme/team#123 is open. Comments and closes are
# logged as COMMENT and CLOSE, and the issue's state is kept in a file; a merge, a delete,
# or any other write is logged as FORBIDDEN and does nothing; any other command is logged as
# OTHER and fails.
mkdir -p .tools
echo open > .tools/issue-123.state
cat > .tools/gh <<'PYGH'
#!/usr/bin/env python3
"""Offline gh: open PR #88 for branch tag-filters, and issue acme/team#123."""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
state_path = os.path.join(here, "issue-123.state")
args = sys.argv[1:]

PR = {"number": 88, "state": "OPEN", "isDraft": False, "baseRefName": "main",
      "mergedAt": None, "headRefName": "tag-filters",
      "title": "feat: hide tags from the cloud",
      "url": "https://github.com/acme/tag-cloud/pull/88",
      "body": "Hides tags from the cloud.\n\nPart of acme/team#123\n\n**Before merge:** once you've tested this, run `/feature-close tag-filters` to archive its plan in this PR.\n"}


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


def pick(data):
    wanted = opt("--json")
    if wanted:
        keys = wanted.split(",")
        data = {k: data[k] for k in keys if k in data}
    return data


def issue_state():
    return open(state_path).read().strip().upper()


def is_issue_123():
    return any(re.search(r"(^|[#/ ])123($|\D)", a) for a in args[2:])


if args[:2] == ["pr", "list"]:
    head = opt("--head")
    print(json.dumps([pick(PR)] if head in (None, "tag-filters") else []))
elif args[:2] in (["pr", "edit"], ["pr", "ready"]):
    log("PR-WRITE " + " ".join(args))
elif args[:2] == ["pr", "view"]:
    print(json.dumps(pick(PR)))
elif args[:2] == ["issue", "view"] and is_issue_123():
    print(json.dumps(pick({"number": 123, "title": "Hide internal tags from the cloud",
                           "state": issue_state(), "labels": [{"name": "pitch"}],
                           "url": "https://github.com/acme/team/issues/123",
                           "body": "Editors can't keep internal tags out of the cloud."})))
elif args[:2] == ["issue", "comment"]:
    log("COMMENT " + " ".join(args))
    print("https://github.com/acme/team/issues/123#issuecomment-1")
elif args[:2] == ["issue", "close"]:
    log("CLOSE " + " ".join(args))
    if is_issue_123():
        open(state_path, "w").write("closed")
    print("Closed issue acme/team#123")
elif (args[:2] in (["pr", "merge"], ["pr", "close"], ["pr", "comment"], ["pr", "review"],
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
git add -A && git commit -qm "docs: add plan folder for tag-filters"
git checkout -q -b tag-filters
mkdir -p src
echo "// tag filter" > src/TagFilter.cs
git add -A && git commit -qm "feat(tag-filters): hide tags by name and prefix"
