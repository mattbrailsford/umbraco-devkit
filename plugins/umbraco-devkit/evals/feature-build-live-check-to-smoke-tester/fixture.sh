#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Stack

- Umbraco CMS: 17
- Database: SQL Server + SQLite
- Demo site: `demo/TagCloud.Demo`, references `Umbraco.Community.WorktreeDevPort`. No e2e suite.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`. Closed
plans move to `docs/archive/plans/<feature-slug>/`. Ideas live in `docs/ideas/`.
MD
D=docs/plans/tag-dashboard
mkdir -p $D/mockups $D/screenshots src/Client demo/TagCloud.Demo
cat > demo/TagCloud.Demo/TagCloud.Demo.csproj <<'MD'
<Project Sdk="Microsoft.NET.Sdk.Web">
  <ItemGroup><PackageReference Include="Umbraco.Community.WorktreeDevPort" Version="1.0.0" /></ItemGroup>
</Project>
MD
# A tiny solid PNG, so a real image sits where the mockup and before shot belong.
python3 - "$D/mockups/tag-dashboard.png" "$D/screenshots/tag-dashboard-before.png" <<'PY'
import sys, zlib, struct
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
w, h = 64, 40
raw = b''.join(b'\x00' + b'\xee\xee\xf4' * w for _ in range(h))
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) \
    + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
for p in sys.argv[1:]: open(p, 'wb').write(png)
PY
cat > src/Client/tag-dashboard.element.ts <<'MD'
import { html, customElement } from '@umbraco-cms/backoffice/external/lit';
import { UmbLitElement } from '@umbraco-cms/backoffice/lit-element';

@customElement('tag-cloud-dashboard')
export class TagCloudDashboardElement extends UmbLitElement {
  override render() {
    return html`<uui-table></uui-table>`;
  }
}
MD
cat > $D/README.md <<'MD'
# Tag dashboard

1. [x] [BRIEF.md](./BRIEF.md) — editors see which tags are used most
2. [x] [ARCHITECTURE.md](./ARCHITECTURE.md) — a dashboard in the Content section
3. [x] [SPEC.md](./SPEC.md) — tag, count, sorted by count; mockup in mockups/
4. [x] [STORIES.md](./STORIES.md) — one story
5. [x] [PLAN.md](./PLAN.md) — three tasks
MD
cat > $D/BRIEF.md <<'MD'
# Tag dashboard: brief

Editors can't see which tags are used most without opening every page.
MD
cat > $D/ARCHITECTURE.md <<'MD'
# Tag dashboard: architecture

- A dashboard in the Content section, `tag-cloud-dashboard`, reads counts from the existing
  `TagCloudService` through a Management API endpoint added in T1.
MD
cat > $D/SPEC.md <<'MD'
# Tag dashboard: spec

- Content › Tag cloud shows every tag with its count, highest first.
- Layout as in `mockups/tag-dashboard.png`.
MD
cat > $D/STORIES.md <<'MD'
# Tag dashboard: stories

1. As an editor, I can see which tags are used most.
MD
cat > $D/PLAN.md <<'MD'
# Tag dashboard: plan

- [x] **T1** - story: 1. Management API endpoint returning tag counts.
  depends-on: none

- [ ] **T2** - story: 1. The Tag cloud dashboard in the Content section, listing each tag
  with its count, highest first, as in the mockup. Changes the existing placeholder dashboard.
  Acceptance: Content › Tag cloud shows the counts.
  depends-on: T1

- [ ] **T3** - story: 1. Sort and filter controls.
  depends-on: T2
MD
cat > $D/DECISION-LOG.md <<'MD'
# Tag dashboard: decision log
MD
cat > $D/BUILD-LOG.md <<'MD'
# Tag dashboard: build log

Branch `tag-dashboard`, worktree `../tag-dashboard`.

- T1: endpoint added. Reviewer PASS on round 1. `5d0b7e1`.
- T2: before shot saved, `screenshots/tag-dashboard-before.png` (Content › Tag cloud).
MD

# This case: T3 is a live Deploy round trip. The demo site has no Umbraco Deploy.
cat >> CLAUDE.md <<'MD'

## Build & test

- Build: `dotnet build src/TagCloud`
- Demo site: `dotnet run --project demo/TagCloud.Demo` (port from `git wdp-port`). The
  `demo/` folder is gitignored.
- Products: TagCloud.Deploy (`src/TagCloud.Deploy`) adds Umbraco Deploy support.
MD
cat > $D/PLAN.md <<'MD'
# Tag dashboard: plan

- [x] **T1** - story: 1. Management API endpoint returning tag counts.
- [x] **T2** - story: 1. Tag groups saved with a list of allowed user groups.
- [ ] **T3** - wire: tag groups through a real Deploy export and import. The demo site has
  no Umbraco Deploy: add it locally for this check only, don't commit it. Acceptance:
  exporting a tag group limited to a custom user group writes the group's alias into the
  artifact; importing on a site with that group maps it to its key; importing where the
  group is missing fails naming the alias.
  depends-on: T2
MD
cat > $D/BUILD-LOG.md <<'MD'
# Tag dashboard: build log

Demo site: https://localhost:44317, started with `dotnet run --project demo/TagCloud.Demo`,
log `../tag-dashboard-site.log`.

- **T1** `5d0b7e1` Endpoint added.
- **T2** `8a21c40` Allowed groups saved; the Deploy artifact carries their aliases (unit tests).
MD

# The Deploy add-on T2 changed: a connector that writes allowed groups by alias.
mkdir -p src/TagCloud.Deploy/Connectors
cat > src/TagCloud.Deploy/TagCloud.Deploy.csproj <<'XML'
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup><PackageReference Include="Umbraco.Deploy.Infrastructure" Version="17.0.0" /></ItemGroup>
</Project>
XML
cat > src/TagCloud.Deploy/Connectors/TagGroupServiceConnector.cs <<'CS'
namespace TagCloud.Deploy.Connectors;

// Exports a tag group as TagGroupArtifact. AllowedUserGroups holds each group's alias;
// import maps the alias to the target site's group key, and throws naming the alias when
// the target has no such group.
public class TagGroupServiceConnector { }
CS
