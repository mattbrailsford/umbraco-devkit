#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.Digest

An Umbraco 17 package (C#), SQL Server and SQLite.

## Feature workflow

- Plan folders: one per feature, in a `plans` folder under `docs`
- Trunk branch: `main`
MD
plan=docs/plans
plan="$plan/weekly-digest"
mkdir -p "$plan" prs src/Umbraco.Community.Digest
cat > "$plan/BRIEF.md" <<'MD'
# Brief: Weekly digest

Editors forget which pages they left in draft. They get one email a week listing their drafts.

Source idea: acme/team#50
Spike: acme/spikes#7
Spike: acme/spikes#8

## Why now

Two customers asked for this quarter.

## Done when

- An editor gets one email a week listing their drafts, and can do nothing else to receive it.

## Not doing

- Per-editor schedules.
MD
cat > "$plan/DECISION-LOG.md" <<'MD'
# Decision log
MD
cat > prs/spikes-7.md <<'MD'
Repo: acme/spikes
PR: #7
Title: Spike: running the weekly send
State: closed (not merged)
Draft: yes

Part of acme/team#50

## Outcome

Run the weekly send inside the site as a hosted background service. It worked on a single
instance and needs no extra infrastructure. Recommendation: schedule the send in the site's own
process, with a database lock so only one server sends.

Code: `DigestSender.cs` in the PR (a `BackgroundService` with a timer).
MD
cat > prs/spikes-8.md <<'MD'
Repo: acme/spikes
PR: #8
Title: Spike: running the weekly send
State: closed (not merged)
Draft: yes

Part of acme/team#50

## Outcome

Do not run the weekly send inside the site: it was skipped whenever the site restarted or
idled out. Recommendation: expose one endpoint that sends the digest and let the host's own
scheduler call it once a week.

Code: `DigestEndpoint.cs` in the PR (a Management API controller action).
MD
cat > prs/spikes-7-DigestSender.cs <<'MD'
public class DigestSender : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromDays(7));
        while (await timer.WaitForNextTickAsync(stoppingToken)) { /* send */ }
    }
}
MD
git init -q -b main
git add -A
git -c user.email=t@t -c user.name=t commit -q -m "init"
