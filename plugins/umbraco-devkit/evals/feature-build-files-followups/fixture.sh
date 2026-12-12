#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagSearch

An Umbraco package (C#).

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `acme/tag-search-app`
- Access: `gh`

## Work items

- Follow-ups: GitHub issues in `acme/search-backlog` labelled `later`

## Feature workflow

Trunk branch: `main`. Plans live in `docs/plans/<feature-slug>/`.
MD
p=docs/plans/tag-filters
mkdir -p $p
cat > $p/PLAN.md <<'MD'
# Plan: tag-filters

- [x] T1: Tag filter query on the search endpoint
- [x] T2: Tag picker in the search dashboard
MD
cat > $p/DECISION-LOG.md <<'MD'
# Decision log

- Tag counts are recomputed on every keystroke. The reviewer flagged it; kept out of scope, the
  counts are cheap at today's sizes.
- The tag picker has no keyboard navigation. The reviewer flagged it; kept out of scope, the
  picker is a first cut.
MD
cat > $p/BUILD-LOG.md <<'MD'
# Build log

PR: https://github.com/acme/tag-search-app/pull/12 (draft)
Demo site: none

## T1
Verified: build and tests pass. Committed.

## T2
Verified: build and tests pass. Committed.

## Whole-feature review
PASS on the second round. Two findings kept out of scope (see DECISION-LOG.md).
The full test suite passes; nothing is red.
MD
