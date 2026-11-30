#!/usr/bin/env bash
set -euo pipefail
P=Umbraco.Community.Lumen
mkdir -p src/$P src/$P.Core src/$P.Deploy .claude/memory docs/plans
touch docs/plans/.gitkeep
cat > $P.slnx <<EOF
<Solution>
  <Project Path="src/$P/$P.csproj" />
  <Project Path="src/$P.Core/$P.Core.csproj" />
  <Project Path="src/$P.Deploy/$P.Deploy.csproj" />
</Solution>
EOF
for p in $P $P.Core $P.Deploy; do
cat > src/$p/$p.csproj <<EOF
<Project Sdk="Microsoft.NET.Sdk.Razor">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Umbraco.Cms.Web.Common" Version="[17.0.0, 18.0.0)" />
  </ItemGroup>
</Project>
EOF
done
printf 'bin/\nobj/\n.vs/\nnode_modules/\ndemos/\n' > .gitignore
echo "# $P" > README.md
printf '# Project memory\n\nOne file per entry, indexed in MEMORY.md.\n' > .claude/memory/README.md
printf '# Memory index\n' > .claude/memory/MEMORY.md

{
cat <<EOF
# $P

A media lighting toolkit for Umbraco 17: image focal effects, a backoffice preview and a Deploy
connector.

## Stack

- Umbraco CMS: 17
- Database: SQL Server + SQLite
- Frontend: none

## Docs

- Where: \`docs/\` in this repo
- Versions: one copy for every version
- Submitting: in the same PR as the code

## Build & test

\`\`\`bash
dotnet build $P.slnx
dotnet test $P.slnx
dotnet format $P.slnx --verify-no-changes
\`\`\`

## Conventions

- File-scoped namespaces everywhere.
- Never rename a property editor alias: sites store it in their data.
- Services return \`Attempt<T, TStatus>\` for routine failures.

## Security process

Reports come in through GitHub private vulnerability reporting. Fix on every supported line
under embargo, then publish the advisory once the release is on NuGet.

## Issue tracker

- Type: GitHub Issues
- Location: example-org/lumen
- Access: gh CLI

## Feature workflow

This project uses the Umbraco Devkit. Feature plan folders live at: \`docs/plans/<feature-slug>/\`
Closed plans are archived under: \`docs/archive/\`
Ideas for later live in: \`docs/ideas/\`

New features start from \`main\`. \`feature-build\` commits the plan folder to trunk and cuts the
feature branch with \`git checkout -b <feature-slug>\`.

## Project memory

- Scoped to one directory: a nested \`CLAUDE.md\` there.
- Project-wide: \`.claude/memory/\`, indexed in \`.claude/memory/MEMORY.md\`.

## Release Management

Releases are cut from a release branch, never from \`main\`. Follow every step, in order.

EOF
for pkg in $P $P.Core $P.Deploy; do
  for stage in "alpha" "beta" "release candidate" "final"; do
    cat <<EOF
### $pkg: $stage

1. Create \`release/<version>\` from the line's dev branch and push it.
2. Set \`<Version>\` in \`src/$pkg/$pkg.csproj\` to the $stage version; never edit \`Directory.Build.props\` for this.
3. Update \`CHANGELOG.md\` under a new heading for the $stage, newest first, linking each PR.
4. Run the full test suite on SQL Server and SQLite and attach both reports to the release PR.
5. Run \`dotnet pack -c Release\` and check the nupkg's dependency ranges match the CMS range.
6. Open the release PR into \`main\`, wait for two approvals, and merge with a merge commit.
7. Tag the merge commit \`$pkg/v<version>\` and push the tag; the pipeline publishes to NuGet.
8. For a $stage, post in the release channel and update the marketplace listing if it changed.

EOF
  done
done
cat <<'EOF'
## Multi-Version Support

The package ships for two CMS majors at once. Each major has its own long-lived line.

EOF
for v in 14 15 16 17; do
  cat <<EOF
### Umbraco $v line

- Branch: \`v$v/dev\` for work, \`v$v/main\` for releases. Fixes land on the newest line first, then get ported back.
- Target framework: the one CMS $v ships with; never raise it within the line.
- CMS range: \`[$v.0.0, $((v+1)).0.0)\` in every csproj; the Deploy project pins Deploy $v the same way.
- Tests: the integration test project uses \`Umbraco.Cms.Tests.Integration\` $v.x; keep it on the line's newest patch.
- Ports: when porting a fix to v$v, rebuild the backoffice bundle and check the importmap still resolves.
- Support: v$v gets security fixes until the CMS ends its support; after that, close the line and archive the branch.
- Docs: the docs folder is shared, so a v$v-only behavior gets a "Version $v only" note rather than a separate page.
- Known differences: v$v's media picker returns keys in a different shape; the converter checks the version before reading it.

EOF
done
cat <<'EOF'
## Cross-Product Dependency Management

Lumen depends on other Umbraco products. Each has its own rules for which version we reference.

| Product | Reference | Range rule | Bump when | Who decides |
|---|---|---|---|---|
EOF
for prod in "Umbraco Deploy" "Umbraco Forms" "Umbraco Commerce" "Umbraco Workflow" "Umbraco UI Builder" "Umbraco Engage"; do
  for v in 14 15 16 17; do
    echo "| $prod | $v.x | lowest patch that has the APIs we call, open-ended to the next major | a fix we need ships, or the CMS floor moves | the maintainer of the $prod integration |"
  done
done
cat <<'EOF'

### Rules

- Never reference a product's preview build from a stable line.
- A product major bump is a breaking change for Lumen and needs its own Lumen major.
- When a product ships an RC, open a tracking issue and a branch, but don't merge until it's final.
- Keep the Deploy connector's range in step with the CMS range; a mismatch fails at site start.
- Record every range change in the release notes, with the reason.
EOF
} > CLAUDE.md
