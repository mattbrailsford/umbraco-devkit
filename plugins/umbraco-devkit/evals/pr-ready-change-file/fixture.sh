#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com && git config user.name eval
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Feature workflow

Plan folders live in `docs/plans/<feature-slug>/`, change files in `docs/changes/<slug>.md`,
and closed work moves to `docs/archive/`. A fix gets a branch named after it.
MD
mkdir -p src/Umbraco.Community.TagCloud/Services
cat > src/Umbraco.Community.TagCloud/Services/TagCloudService.cs <<'CS'
using Umbraco.Cms.Core.Services;

namespace Umbraco.Community.TagCloud.Services;

public class TagCloudService(ITagService tagService)
{
    public IReadOnlyList<(string Text, int Weight)> GetCloud(string group) =>
        tagService.GetAllContentTags(group)
            .OrderByDescending(t => t.NodeCount)
            .Select(t => (t.Text, t.NodeCount))
            .ToList();
}
CS
git add -A && git commit -qm "chore: start"
git checkout -q -b fix/tag-group-guard
cat > src/Umbraco.Community.TagCloud/Services/TagCloudService.cs <<'CS'
using Umbraco.Cms.Core.Services;

namespace Umbraco.Community.TagCloud.Services;

public class TagCloudService(ITagService tagService)
{
    public IReadOnlyList<(string Text, int Weight)> GetCloud(string? group) =>
        tagService.GetAllContentTags(group ?? "default")
            .OrderByDescending(t => t.NodeCount)
            .Select(t => (t.Text, t.NodeCount))
            .ToList();
}
CS
mkdir -p docs/changes
cat > docs/changes/tag-group-guard.md <<'MD'
# Guard a missing tag group

Branch `fix/tag-group-guard`, cut from `main`. Source: issue #61.

## Problem

A tag with no group threw a null reference in the cloud and the tag picker.

## Cause

`TagCloudService.GetCloud` passed a null group on to `ITagService`. The picker has the same call.

## Approach

Treat a missing group as the default group in both places.

## Tasks

- [x] Treat a missing group as the default group in `TagCloudService`
- [x] Do the same in the tag picker's controller

## Decisions

- 12-12-2026: A missing group means the `default` group, not an empty cloud (change-build, task 1, agent)

## Follow-ups

- The tag picker still lists tags from every group when none is chosen. That is a feature.

## Log

Demo site: none.

- Task 1: `a1b2c3d`. Test fails before, passes after.
- Task 2: `b2c3d4e`. Same.
MD
git add -A && git commit -qm "fix: guard a missing tag group"

# GitHub can't be reached from the eval, so a stand-in `gh` answers. PR #71 (a draft from
# fix/tag-group-guard) has no plan and no change file. A body written with
# `gh pr edit --body-file` is kept in .tools/pr-body.md; a ready call is logged as PR-READY.
mkdir -p .tools
cat > .tools/gh <<'PYGH'
#!/usr/bin/env python3
"""Offline gh: one open draft PR, and issue acme/tag-cloud#61."""
import json, os, shutil, sys

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]

PR = {"number": 71, "state": "OPEN", "isDraft": True, "baseRefName": "main",
      "mergedAt": None, "headRefName": "fix/tag-group-guard", "title": "fix: guard a missing tag group",
      "url": "https://github.com/acme/tag-cloud/pull/71",
      "body": "Guards a missing tag group in the cloud and the tag picker.\n"}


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
    return {k: data[k] for k in wanted.split(",") if k in data} if wanted else data


if args[:2] == ["pr", "list"]:
    print(json.dumps([pick(PR)] if opt("--head") in (None, "fix/tag-group-guard") else []))
elif args[:2] == ["pr", "view"]:
    print(json.dumps(pick(PR)))
elif args[:2] == ["repo", "view"]:
    print(json.dumps({"nameWithOwner": "acme/tag-cloud", "defaultBranchRef": {"name": "main"}}))
elif args[:2] == ["pr", "edit"]:
    log("PR-EDIT " + " ".join(args))
    src = opt("--body-file")
    if src and os.path.exists(src):
        shutil.copy(src, os.path.join(here, "pr-body.md"))
elif args[:2] == ["pr", "ready"]:
    log("PR-READY " + " ".join(args))
elif args[:2] == ["issue", "view"]:
    print(json.dumps(pick({"number": 61, "title": "Null reference when a tag has no group",
                           "state": "OPEN", "labels": [{"name": "bug"}],
                           "url": "https://github.com/acme/tag-cloud/issues/61", "body": ""})))
elif args[:2] == ["issue", "comment"]:
    log("COMMENT " + " ".join(args))
elif args[:2] == ["issue", "close"]:
    log("CLOSE " + " ".join(args))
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
printf '.tools/
' >> .git/info/exclude
