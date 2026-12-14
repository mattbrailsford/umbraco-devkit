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
- **13-12-2026** issue-labels follows Work state contract 1.6 (gist revision d8f83e81287c9aa990cab1e07a39d8e6cd5d6183): optional `Release labels` setting, `{package}` in `Release tags` and the label pattern (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** One Released comment per issue, extended as each release ships, one marker per release side by side in contract order; a version line is a package and a major (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** Previous-tag rules: a final release skips prereleases, falls back to any line of the same package, then to an rc when there is no final at all; nothing is written when no earlier tag exists (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** Races: the contract requires only the outcome; sync-release handles every release tag on the triggering tag's commit in one run, reads the comment back after a write and merges (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** Duplicates: an exact duplicate Released comment is folded into the oldest, then deleted only when the run edited the oldest and the oldest is read again just before the delete (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** Release job concurrency group is per commit SHA of the tag, never per tag or repo-wide, with cancel-in-progress false (user, contract 1.6 points, 13-12-2026)
- **13-12-2026** Contract 1.5's `from_lines` cases are not run: no devkit script or skill reads a pitch's `From` line (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** The release job's concurrency group is the tag's commit SHA, resolved by a small `resolve` job (`gh api commits/refs/tags/<tag>`, so a same-named branch is never picked), because an expression can't turn a tag name into a commit and github.sha is the wrong commit for a workflow_call or a manual run on a branch (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** Read "highest earlier final, else highest earlier of any kind" as the contract's "same line first, then any line": a lower version is never on a higher line, so the results are identical and one step does it (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** A run that finds every marker it handles already on the issue writes and cleans up nothing, even when several comments carry markers; a run that wrote cleans up after reading back (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** Release label pattern checks use the state label prefixes from config (text up to the first `/`) plus `state/`, the fixed tracking prefixes, and the type label names from `Type labels` (default `bug`/`enhancement`) (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** Labels are added with the REST add-labels call, one per call, which also makes a label the repo lacks; a repo with packages that differ only by case writes no label for either (feature-build, contract 1.6 follow-up, agent)
- **13-12-2026** issue-labels' After a release section points to sync-release and contract 1.6 and restates none of its rules; Release search is devkit-only and never read by the script (feature-build, task 16, agent)
- **13-12-2026** The new eval is tagged workflow as STORIES requires, so the coverage report now treats issue-labels as a workflow skill and ignores the covers line (feature-build, task 16, agent)
- **13-12-2026** pr-plain.md got no Part of slot, because a plain PR has no BRIEF to name a source (feature-build, whole-feature review fix, agent)
- **13-12-2026** SPEC R19 ("never labels") is superseded by contract 1.6 release labels (whole-feature review, user)
- **12-12-2026, feature-design.** A feature started from a pitch or idea reads the Outcome of
  any spike that names it (R30). A spike's code is thrown away, so without this what it
  learned was lost unless someone pointed the next phase at the PR by hand.
- **12-12-2026, feature-design.** A pitch finds its idea's spikes through its `From` line (R31),
  not only spikes naming the pitch. The tracking tool already wrote that line when it opened a
  pitch; contract 1.5 makes it a shared format, so the devkit reads it without knowing the tool.
- **12-12-2026, feature-design.** An idea can need several spikes before work starts, so a
  brief may list many. When their Outcomes disagree, `feature-design` asks (R32) rather than
  picking one. Contract 1.5 now says a pitch's `From` line may name more than one spike.
- **13-12-2026** Main's T5 extension (spike Outcomes, R30-R32) became T22, since T5 was already built (merge, agent)
- **13-12-2026** Supersedes the 13-12-2026 entry saying no devkit skill reads a pitch's `From` line: `feature-explore` now reads it (R31), so `work-items` has a "From lines" section with the contract 1.5 format and `feature-explore` points to it. No script reads it yet, so the `from_lines` cases are still not run (feature-build, task T22 fix round, agent)
- **13-12-2026** (feature-build, task T22, agent) feature-close Preflight: a message that already approves the close of an already-archived plan's source issue counts as the yes, so it isn't asked again (small extra from the merge review).
- **13-12-2026** (feature-build, task T22, agent) Added a From lines section to work-items and two extra eval cases (pitch From, design spike conflict) beyond the plan's single explore eval, per review.
- **13-12-2026, feature-build (user).** `pr-ready` and `plan-drop` replace `feature-close`
  in this PR (T23-T25). A close step after the merge cost an extra PR and got skipped
  (Umbraco.AI had shipped plans still unarchived months later), and running a close twice,
  or `/change-build <slug>` as a close, made no sense. The source issue closes through
  `Closes #N` on merge. T17 now runs after T25, and its bump is major (9.0.0), not minor.
- **13-12-2026** pr-ready merges only when asked (--merge or the user's words); never offered otherwise; one yes names the merge; waits for checks; no CLAUDE.md setting (user, 13-12-2026)
- **13-12-2026** Build flows still fill the draft PR description at build end; hand-offs should say test locally (demo site or pr-demo) then run /pr-ready. Those hand-off edits (feature-build, change-build, major-upgrade, quick-fix) are left for T25 (user, 13-12-2026)
- **13-12-2026** pr-ready keeps a still-current description: pr-describe ends bodies with a described-at marker; with no non-plan commits since it, pr-ready runs pr-describe --lines-only, else a full rewrite; decided before any edit (feature-build, task T23, agent)
- **13-12-2026** Part of never replaces Closes and an existing Part of line stays, per SPEC R9/R10; the PR that merges last carries Closes, other version lines get Part of and --archived-by (feature-build, task T23, agent)
- **13-12-2026** git-workflow has no merge-method or post-merge cleanup section; pr-ready points to pr-review's merge step and states the cleanup offer in one line. T25 may add the section (feature-build, task T23, agent)
- **13-12-2026** plan-drop is named in pr-ready without backticks so check-skill-refs passes; T24/T25 should point it at the real skill (feature-build, task T23, agent)
- **13-12-2026** A dropped beta or RC upgrade file is archived by plan-drop, unlike pr-ready which keeps a live one for the next refresh, since no refresh is coming (feature-build, task T24, agent)
- **13-12-2026** plan-drop archives a change or upgrade file that exists only on a closed branch by cutting the drop branch and checking the file out of the closed branch, so the PR adds it to trunk already archived (feature-build, task T24, agent)
- **13-12-2026** plan-links check findings on the plan-drop eval fixture and grader are kept: the eval must name the plan folder it moves (feature-build, task T24, agent)
- **13-12-2026** Release notes (for the PR's Good to know): /feature-close is gone; /pr-ready (before merge) and /plan-drop replace it; existing projects should update their CLAUDE.md pipeline line, and a project-init rerun offers this. The repo keeps no changelog file (feature-build, task T25, agent)
- **13-12-2026** A merged PR whose upgrade or change file was never archived has no skill route now: pr-ready and plan-drop stop on a merged PR, so major-upgrade and change-build tell the user to move it by hand in a small PR; open question for the user (feature-build, task T25, agent)
- **13-12-2026** feature-close evals: 4 deleted (3 covered by pr-ready-asks-first, pr-ready-unfinished-plan, pr-ready-closes-source; 2 tested the comment-then-close and post-merge run that no longer exist), feature-close-source-left-open moved to pr-ready-source-left-open; new pr-ready-two-version-lines written, not run (feature-build, task T25, agent)
- **13-12-2026** CLAUDE.md cross-owner write 4 (Status line) and archive moves now belong to pr-ready and plan-drop; families table gained a Plans row (feature-build, task T25, user)
- **13-12-2026** docs/eval-scores.json still holds feature-close-open-pr and feature-close-unfinished-plan entries; T17 records scores and clears them (feature-build, task T25, agent)
- **13-12-2026, feature-build (user).** `plan-drop` becomes `plan-archive` (T26) and also
  archives a shipped plan that `pr-ready` missed, so a merged PR's plan still has a skill.
  Umbraco.AI had three such plans. The normal path stays `pr-ready`, before the merge.
- **13-12-2026** plan-drop is allowlisted in skill-ref-allowlist.txt as the old name in the plan's rename history (feature-build, task T26, agent)
- **13-12-2026** Reviewer suggestions left unapplied after PASS: pr-ready should skip beta/RC upgrade files in its /plan-archive pointer; project-init template CLAUDE.md line 51 names plan-archive only for dropped plans; pr-ready description has no pointer to plan-archive (feature-build, task T26, agent)
- **13-12-2026** The entry about a merged, unarchived upgrade or change file being moved by hand is superseded by T26: `/plan-archive` handles it. ARCHITECTURE.md and SPEC.md still name feature-close as history; feature-design owns those files, and pr-ready, plan-archive and T23-T26 supersede them (feature-build, agent)
- **14-12-2026** T17 bumps to 9.0.0, not minor, because T25 removed feature-close (feature-build, task 17, user)
