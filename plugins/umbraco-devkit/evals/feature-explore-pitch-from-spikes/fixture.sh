#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.Digest

An Umbraco package (C#).

## Feature workflow

- Plan folders: one per feature, in a `plans` folder under `docs`
- Trunk branch: `main`

## Work items

- Ideas: GitHub issues in `acme/team` labelled `idea`
- Pitches: GitHub issues in `acme/team` labelled `pitch`
- Spikes: draft PRs in `acme/spikes` labelled `spike`
MD
cat > idea-50.md <<'MD'
Repo: acme/team
Issue: #50
Title: Weekly digest email of unpublished changes
Labels: idea

### Problem

Editors forget which pages they left in draft.
MD
cat > pitch-60.md <<'MD'
Repo: acme/team
Issue: #60
Title: Weekly digest email, first slice
Labels: pitch

### Problem

Editors forget which pages they left in draft, and nothing tells them. We are not sure how
the digest should work on sites with several languages, or which drafts are worth listing.

### Why now

Two customers asked for this quarter.

### What done means

An editor gets one email a week listing their drafts.

### What we won't do

- Per-editor schedules. One weekly send is enough.

From #50, acme/spikes#8
MD
mkdir prs
cat > prs/spikes-7.md <<'MD'
Repo: acme/spikes
PR: #7
Title: Spike: digest for multi-language sites
Labels: spike
State: closed (not merged)
Draft: yes

Part of acme/team#50

## Outcome

Editors on multi-language sites want one email that lists their drafts in all languages
together, not one email per language. Recommendation: one combined email per editor.
MD
cat > prs/spikes-8.md <<'MD'
Repo: acme/spikes
PR: #8
Title: Spike: which drafts to list
Labels: spike
State: closed (not merged)
Draft: yes

Part of acme/team#60

## Outcome

Only drafts untouched for 14 days are worth listing. Shorter lists get read, longer ones get
ignored. Recommendation: list drafts not edited in the last 14 days.
MD
cat > prs/spikes-9.md <<'MD'
Repo: acme/spikes
PR: #9
Title: Spike: social card previews
Labels: spike
State: open
Draft: yes

Part of acme/team#51

## Outcome

Previews render fine with the default tags. Recommendation: no extra work.
MD
git init -q -b main
git add -A
git -c user.email=t@t -c user.name=t commit -q -m "init"
