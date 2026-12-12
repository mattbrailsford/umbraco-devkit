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

Trunk branch: `main`. Change files live in `docs/changes/<slug>.md`.
MD
mkdir -p docs/changes
cat > docs/changes/webhook-retry.md <<'MD'
# webhook-retry

Branch `fix/webhook-retry`, cut from `main`. Source: asked in chat.

Retry failed webhook deliveries with backoff. PR #41 is open and the reviewer passed it.

## Tasks

- [x] Retry with exponential backoff
- [x] Stop after five attempts

## Follow-ups

- Failed deliveries after the fifth attempt are dropped silently. They should show in the log.
- The retry delays are hard-coded. Make them a setting.
- The delivery history dashboard doesn't show the attempt count.

## Log

Demo site: none.
MD
