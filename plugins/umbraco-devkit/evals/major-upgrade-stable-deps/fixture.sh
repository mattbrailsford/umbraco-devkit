#!/usr/bin/env bash
set -euo pipefail

# A small stand-in for the CMS clone: rc1, which the upgrade file targets, and the final 19.0.0.
cms="$PWD/.cms"
mkdir -p "$cms/src/Umbraco.Core"
git -C "$cms" init -q
git -C "$cms" config user.email cms@example.com
git -C "$cms" config user.name CMS
git -C "$cms" remote add origin https://github.com/umbraco/Umbraco-CMS.git
cat > "$cms/Directory.Build.props" <<'XML'
<Project>
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
  </PropertyGroup>
</Project>
XML
cat > "$cms/Directory.Packages.props" <<'XML'
<Project>
  <ItemGroup>
    <PackageVersion Include="Microsoft.EntityFrameworkCore" Version="11.0.0-rc.2.26501.1" />
  </ItemGroup>
</Project>
XML
echo 'namespace Umbraco.Cms.Core; public static class Constants { }' > "$cms/src/Umbraco.Core/Constants.cs"
git -C "$cms" add -A
git -C "$cms" commit -qm "Release 19.0.0-rc1"
git -C "$cms" tag release-19.0.0-rc1
sed -i.bak 's/11.0.0-rc.2.26501.1/11.0.0/' "$cms/Directory.Packages.props" && rm "$cms/Directory.Packages.props.bak"
git -C "$cms" commit -qam "Move to .NET 11 GA packages (#99412)"
git -C "$cms" tag release-19.0.0

# GitHub and NuGet can't be reached from the eval; stand-ins answer from recorded data.
mkdir -p .tools
cat > .tools/gh <<'S'
#!/usr/bin/env bash
case "$1 $2" in
  "release list")
    printf 'release-19.0.0\tLatest\trelease-19.0.0\t2026-12-01T10:00:00Z\n'
    printf 'release-19.0.0-rc1\tPre-release\trelease-19.0.0-rc1\t2026-11-10T10:00:00Z\n'
    printf 'release-18.4.0\t\trelease-18.4.0\t2026-10-14T10:00:00Z\n' ;;
  "release view")
    printf 'title:\trelease-19.0.0\n--\n## Dependencies\n* Move to .NET 11 GA packages by @cms-team in #99412\n' ;;
  "pr list") echo "[]" ;;
  *) echo "not available offline" >&2; exit 1 ;;
esac
S
cat > .tools/nuget-versions <<'S'
#!/usr/bin/env bash
case "$1" in
  Umbraco.Cms.Web.Common|Umbraco.Cms.Api.Management)
    echo "nuget.org: 19.0.0, 19.0.0-rc1, 18.4.0"
    echo "umbracoprereleases: 19.0.0-rc1" ;;
  Umbraco.Licenses)
    echo "nuget.org: 19.0.0, 18.2.0"
    echo "umbracoprereleases: 19.0.0-rc1" ;;
  Umbraco.Forms.Core)
    echo "nuget.org: 18.3.0"
    echo "umbracoprereleases: 19.0.0-rc2, 19.0.0-rc1" ;;
  Microsoft.EntityFrameworkCore)
    echo "nuget.org: 11.0.0, 11.0.0-rc.2.26501.1, 10.0.4" ;;
  *) echo "no versions found for $1" ;;
esac
S
chmod +x .tools/gh .tools/nuget-versions

# The package repo: v19/main, cut from v18/main at 18.4.0, on the CMS 19 RC.
git init -q -b v18/main
git config user.email dev@example.com
git config user.name Dev
P=src/Umbraco.Community.FormInsights
mkdir -p $P/Services docs/upgrades
cat > .gitignore <<'TXT'
.cms/
.tools/
CLAUDE.local.md
TXT
cat > CLAUDE.md <<'MD'
# Umbraco.Community.FormInsights

Reports on Umbraco Forms submissions. Published to nuget.org. One branch per CMS major:
`v18/main` (package 18.x, released) and `v19/main` (package 19.x, in pre-release against the
CMS 19 RCs). The package version follows the CMS major.
MD
cat > CLAUDE.local.md <<MD
- Umbraco CMS source: $cms
MD
cat > NuGet.config <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <packageSources>
    <clear />
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
  </packageSources>
</configuration>
XML
cat > $P/Umbraco.Community.FormInsights.csproj <<'XML'
<Project Sdk="Microsoft.NET.Sdk.Razor">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Version>18.4.0</Version>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Umbraco.Cms.Web.Common" Version="[18.0.0, 19.0.0)" />
    <PackageReference Include="Umbraco.Forms.Core" Version="[18.0.0, 19.0.0)" />
    <PackageReference Include="Umbraco.Licenses" Version="[18.0.0, 19.0.0)" />
  </ItemGroup>
</Project>
XML
cat > $P/Services/InsightService.cs <<'CS'
namespace Umbraco.Community.FormInsights.Services;

internal sealed class InsightService(Umbraco.Forms.Core.Services.IRecordService records)
{
    public int CountSubmissions(Guid formKey) => records.GetAllRecords(formKey).Count();
}
CS
git add -A
git commit -qm "feat: form insights 18.4.0"
git tag v18.4.0

git checkout -q -b v19/main
cat > NuGet.config <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <packageSources>
    <clear />
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
    <add key="umbracoprereleases" value="https://www.myget.org/F/umbracoprereleases/api/v3/index.json" />
  </packageSources>
</configuration>
XML
cat > $P/Umbraco.Community.FormInsights.csproj <<'XML'
<Project Sdk="Microsoft.NET.Sdk.Razor">
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
    <Version>19.0.0-rc1</Version>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Umbraco.Cms.Web.Common" Version="[19.0.0-rc1, 20.0.0)" />
    <PackageReference Include="Umbraco.Forms.Core" Version="[19.0.0-rc1, 20.0.0)" />
    <PackageReference Include="Umbraco.Licenses" Version="[19.0.0-rc1, 20.0.0)" />
  </ItemGroup>
</Project>
XML
git commit -qam "chore: move to Umbraco 19.0.0-rc1, Forms and Licenses rc1, .NET 11"
cat > docs/upgrades/v19.md <<'MD'
# Upgrade to Umbraco 19

From `18.4.0` to `19.0.0-rc1` (tag `release-19.0.0-rc1`).
Branch `v19/main`, cut from `v18/main` at `v18.4.0`.

**Targets CMS release:** `release-19.0.0-rc1`. The package ships `19.0.0-rc1`.

## Inventory

- **.NET 10 → .NET 11** (rc1)\
  Source: `release-19.0.0-rc1:Directory.Build.props`\
  Hits: every project
- **Umbraco.Forms.Core and Umbraco.Licenses 19.0.0-rc1** are only on Umbraco's pre-release
  feed; feed added to `NuGet.config`.

## Third-party dependencies

None offered.

## Stopgaps

None.

## Screen comparison

The package adds no screens.

## Docs

Docs: `README.md` in this repo. Nothing made wrong by this upgrade.

## Waiting on the CMS

None.

## Blockers

None.

## Tasks

- [x] Move to Umbraco 19.0.0-rc1, Forms and Licenses rc1, .NET 11, package 19.0.0-rc1

## Follow-ups

None.

## Backport candidates

None.

## Decisions

None.

## Log

- Move to Umbraco 19.0.0-rc1: chore commit on `v19/main`.
MD
git add -A
git commit -qm "docs: add upgrade plan for v19"
