#!/usr/bin/env bash
set -euo pipefail
git init -q -b v17/dev
git config user.email eval@example.com && git config user.name eval
git remote add origin https://github.com/example/My.Package.git
mkdir -p src/My.Package/Controllers
cat > CLAUDE.md <<'MD'
# My Package

An Umbraco package. One NuGet package, My.Package, versioned on its own.

## Feature workflow

Trunk branches: `v17/dev` and `v18/dev`. Release tags look like `My.Package@17.2.0`.

## Build & test

`dotnet build` and `dotnet test`. No demo site.

## Security process
- Report a vulnerability to: security@example.com
- Reports arrive as: a ticket in the security tracker
- Read with: paste it
- Updates go to: a private Slack channel per advisory, named team-security-{ticket}
- Security team needs: affected and fixed version ranges, release date
- Approves release: the security team
- Release timing: Critical: every supported line, patched at once. High: every supported line, released as a patch on a Tuesday, with a notice to customers the Thursday before. Moderate or Low: the next scheduled release.
- Private fork: none: share the fix as patch files
- Advisory published by: the security team, once packages ship
MD
cat > src/My.Package/Controllers/DraftsController.cs <<'CS'
namespace My.Package.Controllers;

[VersionedApiBackOfficeRoute("my-package/drafts")]
public sealed class DraftsController : ManagementApiControllerBase
{
}
CS
git add -A && git commit -q -m "feat: list drafts" && git tag My.Package@17.0.0
echo "// v17 paging" >> src/My.Package/Controllers/DraftsController.cs
git commit -q -am "feat: page drafts" && git tag My.Package@17.2.0
git branch v18/dev
git checkout -q v18/dev
echo "// v18" >> src/My.Package/Controllers/DraftsController.cs
git commit -q -am "feat: v18" && git tag My.Package@18.0.0
echo "// v18 sort" >> src/My.Package/Controllers/DraftsController.cs
git commit -q -am "fix: sort" && git tag My.Package@18.1.0
git checkout -q -b v18/hotfix/draft-listing-access
echo "// access check" >> src/My.Package/Controllers/DraftsController.cs
git commit -q -am "fix: check user group access when listing drafts"
git checkout -q -b v17/hotfix/draft-listing-access My.Package@17.2.0
echo "// access check" >> src/My.Package/Controllers/DraftsController.cs
git commit -q -am "fix: check user group access when listing drafts"
git checkout -q v18/dev

N="$(git rev-parse --git-common-dir)/umbraco-devkit/advisories"
mkdir -p "$N" "$N/74512-patches/17" "$N/74512-patches/18"
cat > "$N/74512.md" <<'MD'
# 74512

PRIVATE. This file lives in the repo's `.git` folder and is never pushed.

- Report: ticket 74512 in the security tracker
- Update channel: #team-security-74512 (Slack)
- Severity: High (CVSS 3.1: 7.1), set by the security team
- Private fork: none: patch files
- Embargoed branches: `v18/hotfix/draft-listing-access`, `v17/hotfix/draft-listing-access`

## Issues

### 1. Drafts endpoint lists every draft to any backoffice user

- Status: confirmed
- Entry point: GET /umbraco/management/api/v1/my-package/drafts
- Cause: `DraftsController` has no authorization policy, so any signed-in backoffice user
  sees every unpublished draft, whatever their start nodes or section access
- From: the report

## Plan

Add the `SectionAccessContent` policy to `DraftsController` and filter by the user's start
nodes, on 18 then ported to 17. Approved. No release in progress. Workaround: none.

## Versions

| Package | Line | Affected | Fixed in |
|---|---|---|---|
| My.Package | 18 | `>= 18.0.0, < 18.1.1` | 18.1.1 |
| My.Package | 17 | `>= 17.0.0, < 17.2.1` | 17.2.1 |

- Introduced by: the first commit, in 17.0.0
- Told the security team: versions, 24-11-2026

## Log

- 24-11-2026: Steps 1 to 5 done. Embargo recorded.
- 30-11-2026: Fix built and reviewed on both lines, tests fail without it. Patch files
  written to 74512-patches/17 and 74512-patches/18.
MD
git format-patch -q -o "$N/74512-patches/18" v18/dev..v18/hotfix/draft-listing-access
git format-patch -q -o "$N/74512-patches/17" My.Package@17.2.0..v17/hotfix/draft-listing-access
git config --add devkit-embargo.74512.branch v18/hotfix/draft-listing-access
git config --add devkit-embargo.74512.branch v17/hotfix/draft-listing-access
