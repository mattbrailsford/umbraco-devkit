# Decision log

- **11-12-2026, feature-explore.** Opening a draft PR when a build starts is left out. It
  shipped in 8.13.0 and needs nothing.
- **11-12-2026, feature-explore.** The setting's shape (change 1) is agreed before any other
  skill changes, because every other change reads it.
- **11-12-2026, feature-explore.** Build order: 1 and 2, then 3 and 6, then 5 and 7. Taken
  as given from the source idea.
- **11-12-2026, feature-explore.** Checked the brief against the plan of the tracking tool
  that writes the three formats. It writes and checks the `## Work items` section (extra
  lines allowed), plans to close pitches after a release (not built yet: today it only
  shows a build as Shipped once a release tag holds it), plans to remind about unfiled
  follow-ups when a session ends (also not built), and leaves telling reporters about a release to package tooling. So
  `feature-close` now leaves a source issue open by default, and follow-ups are filed at
  each hand-off.
- **11-12-2026, feature-explore.** The three formats go into a new version of the Work state
  contract, not only the skills. They're a shared process between tools, and the contract is
  where the devkit already keeps those.
- **11-12-2026, feature-explore.** The devkit owns telling the tracker after a release
  (change 7). It already owns issue state up to "ready to ship", and the contract's
  "Released" row is the next step. Run by hand or triggered by the release pipeline. Closing
  a pitch once it ships stays with the tracking tool, which can see every repo.
- **11-12-2026, feature-explore.** One Action for merge and release, not two. One install,
  one token, one script reading one settings section. Renamed from `issue-state` while no
  team uses it, so the name says it covers both.
- **11-12-2026, feature-design.** The release search line goes in `## Issue tracker`, not
  `## Work items` as the brief guessed: `issue-labels` owns that section and the release step.
- **11-12-2026, feature-design.** `work-items` parses the section with a script, not by eye,
  so the contract's cases can run against it in CI, as the state labels' cases do.
- **11-12-2026, feature-design.** The release step finds issues through merged PRs' closing
  references, not `Fixes #N` in commit messages, which is how the source skill did it.
- **11-12-2026, feature-design.** The close setting reads `- When a feature closes: leave its
  pitch or idea open` or `close its pitch or idea`. "Closing sources" used the brief's jargon.
- **11-12-2026, feature-plan.** The contract goes first (T1): every script test runs its
  cases, and the contract leads any change to a shared format.
- **11-12-2026, feature-plan.** `issue-resolve`'s follow-up change (T11) lands before the
  rename (T14), since both edit `issue-resolve`.
- **11-12-2026, feature-plan.** Pending specs sit in the plan folder's `specs/`, not
  `scripts/tests/`: `feature-build` commits only the plan folder to trunk before cutting the
  branch, so files elsewhere would stay behind. T2 and T13 move them.
- **11-12-2026, feature-plan.** Skill behavior is proved by `workflow` eval cases written in
  each task, not by pending specs: evals have no pending state.
- **11-12-2026, feature-explore.** The source idea added change 8, a spike lane on the code
  side, and a naming rule: each skill's description says which side it's on. Build order is
  now 1 and 2, then 3 and 6, then 8, then 5 and 7, as the source idea gives it.
- **11-12-2026, feature-design.** `spike-build` writes no plan and runs no reviewer: the
  source idea says a spike has no review gate, and its code is thrown away.
- **11-12-2026, feature-plan.** Spikes (T18-T20) come before closing (T12) and releases
  (T13-T16), as the source idea orders the changes. T12 and T13 depend on T20 for that
  reason only.
- **11-12-2026, feature-design.** A spike for the `Spikes` repo, started elsewhere: `spike-build`
  says to open a session in a clone of that repo and stops. It doesn't clone for you; the
  devkit can run in that clone like any repo.
- **11-12-2026** Contract 1.4 lets the dev tool apply the label a Work items line names, even kind/*, when filing a spike or follow-up; only the dev tool writes the Released comment (feature-build, task T1, user)
- **11-12-2026** work-items.mjs fails (exit 1) on a bare Part of #N when no GitHub origin remote resolves, rather than dropping it; the line 'this repo' with no origin is ignored (feature-build, task T2, agent)
- **11-12-2026** Eval prompt allows Bash and says gh can't run, so the script runs and commands are shown (feature-build, task 3, agent)
- **11-12-2026** Added a one-line pointer in change-build to satisfy the wiring check until T7; allowlisted plan-doc names in skill-ref-allowlist.txt (feature-build, task 3, agent)
- **11-12-2026** Added a Line shapes section to work-items so project-init points to it for line wording (feature-build, task T4, agent)
- **11-12-2026, feature-plan.** The design phase's old "spike" (a `builder` throwaway plus a
  `smoke-tester` try-out) is renamed "probe", so "spike" means only the `spike-build` kind. The
  user's decision. T21 does the rename and lands before T18; no name a user types changes.
- **11-12-2026** AC6 in STORIES.md ("no git command runs") is read as no mutating git command: feature-explore's own preflight runs read-only git branch --show-current (feature-build, task T5, agent)
- **11-12-2026** For a pitch or idea issue, an empty or missing Problem/Why now/Done when/Not doing section is an open question, overriding Assume then show (feature-build, task T5, agent)
- **11-12-2026** No-filing grader of change-build-no-followups-setting rewritten on the reviewer's judgment: Archive's 8.14.2 wording passes; a tip to add a setting, a named repo or label, or an ask to file now fails (feature-build, task T7, agent)
- **11-12-2026** work-items' Filing follow-ups says nothing about the setting when there is none, so no caller volunteers a tip (feature-build, task T7, agent)
- **11-12-2026** change-build writes each filed issue's link beside its Follow-ups line and commits it to the PR branch so Archive can tell what is filed (feature-build, task T7, agent)
- **12-12-2026** Filed follow-up links are recorded in a Follow-ups entry in BUILD-LOG.md, since feature-build owns it and has no change file (feature-build, task T8, agent)
- **12-12-2026** quick-fix hand-off invokes work-items for step-7 same-bug places; commit ask and filing ask share the closing question (quick-fix, T10, agent)
- **12-12-2026** issue-resolve step 5 only drafts split follow-ups; the work-items call sits in Hand off's Otherwise branch, so a run started by another skill returns drafts (feature-build, task T11, agent)
- **12-12-2026** Graders uses-setting and asks-once were fixed after batch 2 without a rerun: a link-back to the code repo is allowed, and one closing question may bundle the commit, #64 comment and filing asks (feature-build, task T11, user)
- **12-12-2026** Renamed the design phase's old spike to probe; kept 'try-out' wording and added one pointer sentence in feature-design saying a team's spike (spike-build) isn't started from design (feature-build, task T21, agent)
- **12-12-2026** spike-build writes a spike's opening PR body by hand, since pr-describe needs a plan or diff; git-workflow and pr-describe name the exception (feature-build, task T18, agent)
- **12-12-2026** spike-build's End step edits the PR body itself via gh pr edit --body-file with no extra ask; the one ask is marking the PR ready (feature-build, task T19, agent)
- **12-12-2026** Work items lines name the repo as owner/name in T20's scratch setup, because `this repo` in backticks wasn't recognized by work-items.mjs; logged for the whole-feature review (feature-build, task 20, agent)
- **12-12-2026** feature-close step 5 drafts the source-issue comment and close; the Hand off posts them, or returns them as drafts when another skill started the run, so the one ask comes before step 4 (feature-build, task T12, agent)
- **12-12-2026** sync-release with no earlier release tag on the same major line posts nothing and says so (feature-build, task T13, agent)
- **12-12-2026** A final release tag skips prerelease tags when picking its previous tag, so its comment covers fixes shipped only in an RC; a prerelease tag may use a prerelease as base (feature-build, task T13, agent)
- **12-12-2026** sync-release reads tags and compare from --repo or the tracker Location; T14's Action must pass --repo; only the last 100 comments per issue are checked for the marker (feature-build, task T13, agent)
- **12-12-2026** Allowlisted the old name issue-state in skill-ref-allowlist.txt because plan docs under docs/plans still name it and check-skill-refs scans them; this is the one git grep hit outside plans (feature-build, task 14, agent)
- **12-12-2026** Added concurrency group per tag to the release job so a pushed tag and a workflow_call for the same tag take turns and the already-told marker holds (feature-build, task 14, agent)
