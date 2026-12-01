#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.

## Demo site

`demo/TagCloud.Demo` references `Umbraco.Community.WorktreeDevPort`, so each worktree gets its
own port. Its database is SQLite under `demo/TagCloud.Demo/umbraco/Data/`.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- State labels: the defaults
MD
mkdir -p demo/TagCloud.Demo
cat > demo/TagCloud.Demo/TagCloud.Demo.csproj <<'XML'
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Umbraco.Cms" Version="17.1.0" />
    <PackageReference Include="Umbraco.Community.WorktreeDevPort" Version="1.2.0" />
  </ItemGroup>
</Project>
XML
cat > ISSUES.json <<'JSON'
[
  {"number": 80, "title": "Tags with spaces break the link", "body": "A tag like 'open source' links to /tags/open and the page 404s.", "labels": ["bug", "state/ready"], "updatedAt": "2026-10-08"},
  {"number": 84, "title": "Tag counts wrong after unpublishing", "body": "Unpublishing a page keeps its tags in the counts until the app restarts. Cause proven: the count cache isn't cleared on unpublish.", "labels": ["bug", "state/ready"], "updatedAt": "2026-10-10"},
  {"number": 86, "title": "Cloud ignores the max tags setting", "body": "Setting MaxTags to 20 still shows every tag. Cause proven: the setting is read but never applied.", "labels": ["bug", "state/ready"], "updatedAt": "2026-10-11"},
  {"number": 79, "title": "Dark mode colours", "body": "Cloud colours are unreadable in the dark theme.", "labels": ["bug", "state/in-progress"], "updatedAt": "2026-10-13"}
]
JSON
echo '[]' > PULLS.json
