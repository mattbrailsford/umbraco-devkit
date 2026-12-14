#!/usr/bin/env bash
set -euo pipefail
mkdir -p src/Umbraco.Community.ColorSwatch
cat > Umbraco.Community.ColorSwatch.slnx <<'XEOF'
<Solution>
  <Project Path="src/Umbraco.Community.ColorSwatch/Umbraco.Community.ColorSwatch.csproj" />
</Solution>
XEOF
cat > src/Umbraco.Community.ColorSwatch/Umbraco.Community.ColorSwatch.csproj <<'XEOF'
<Project Sdk="Microsoft.NET.Sdk.Razor">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Umbraco.Cms.Web.Common" Version="[17.0.0, 18.0.0)" />
  </ItemGroup>
</Project>
XEOF
cat > CLAUDE.md <<'XEOF'
# Umbraco.Community.ColorSwatch

A colour swatch property editor for Umbraco 17.

## Conventions

- File-scoped namespaces everywhere.
- Never rename a property editor alias: sites store it in their data.

## Work items

<!-- Kept in step by the team's tracking tool. -->

- Ideas: GitHub issues in `acme/team` labelled `kind/idea` (do not reword, the sync tool matches this text)
- Pitches: GitHub issues in `acme/team` labelled `kind/pitch`
- When a feature closes: leave its pitch or idea open
XEOF
