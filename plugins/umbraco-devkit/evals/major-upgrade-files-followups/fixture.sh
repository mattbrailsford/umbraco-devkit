#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.Webhooks

An Umbraco package (C#).

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `acme/webhooks`
- Access: `gh`

## Work items

- Follow-ups: GitHub issues in `acme/webhooks-backlog` labelled `later`

## Feature workflow

Trunk branch: `main`. Upgrade files live in `docs/upgrades/v<major>.md`.
MD
mkdir -p docs/upgrades
cat > docs/upgrades/v18.md <<'MD'
# v18

Branch `upgrade/v18`, cut from `main`. Moves the package from Umbraco 17 to 18.0.0. PR #52
is open, its first CI run passed and the reviewer passed it.

## Tasks

- [x] Move the target framework and CMS packages to 18
- [x] Replace the removed notification handler base class
- [x] Update the backoffice entry point manifest

## Backports

None picked.

## Docs

The docs live in this repo. Nothing changed.

## Follow-ups

- The package still reads the obsolete `IPublishedSnapshotAccessor` in one test helper. Remove it once v17 support ends.
- The settings page uses a `uui-button` look that v18 deprecates. Restyle it.
- The webhook list isn't virtualised. Large lists will be slow in v18's new tree.

## Log

Demo site: none.
MD
