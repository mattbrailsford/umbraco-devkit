#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.UsageExport

An Umbraco 17 package (C#). Trunk branch: `main`.

## Build & test

`dotnet build` and `dotnet test`. No demo site.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`.
MD
D=docs/plans/usage-export
mkdir -p $D src/UsageExport
cat > $D/BRIEF.md <<'MD'
# Usage export: brief

Site owners want page usage events in their own Azure storage account.
MD
cat > $D/ARCHITECTURE.md <<'MD'
# Usage export: architecture

- The package sends events to an Event Hub. The hub's Capture setting writes them to a
  storage container, so the package never talks to storage itself.
- Assumption to prove: Capture can write to storage with the hub's managed identity and the
  `Storage Blob Data Contributor` role, with no connection string.
MD
cat > $D/SPEC.md <<'MD'
# Usage export: spec

- Events reach the container within five minutes, with no storage secret in settings.
MD
cat > $D/STORIES.md <<'MD'
# Usage export: stories

1. As a site owner, I can find my usage events in my own storage account.
MD
cat > $D/PLAN.md <<'MD'
# Usage export: plan

- [ ] **T1** - story: 1. Spike, never committed: an Azure CLI script that proves the Capture
  assumption. It creates a storage container, gives the hub's identity the role, turns Capture
  on, sends one event and checks it lands, then cleans up. A platform engineer runs it by hand
  in the team's dev subscription, since we have no access.
  Acceptance: the engineer has a script to run and knows what result to send back.
  depends-on: none

- [ ] **T2** - story: 1. `UsageEventSender`, sending page events to the hub.
  depends-on: T1
MD
cat > $D/DECISION-LOG.md <<'MD'
# Usage export: decision log
MD
cat > $D/BUILD-LOG.md <<'MD'
# Usage export: build log

Branch `usage-export`, worktree `../usage-export`.
MD
