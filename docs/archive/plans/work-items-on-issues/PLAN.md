# Plan: Work items on GitHub issues

22 tasks in 9 groups, in the source idea's order: the setting and starting first, then
linking and follow-ups, then spikes, then closing and releases. Every skill task proves its behavior with an eval case tagged
`workflow`, run with `--ablation none`; every script task with tests in `scripts/tests/`.

## Contract

- [x] **T1** - story: WI1 (AC1-AC10), WI4 (AC1-AC6), WI6 (AC1-AC2), WI7 (AC1-AC2), WI9
  (AC2-AC3). Draft the
  next version of the Work state contract: the `## Work items` grammar (issues, files, chat,
  the `Spikes` line, and the `When a feature closes` line), the `Part of` line, issue-form sections matched by
  meaning, and the "Released" row's comment with its `<!-- released: <version> -->` marker
  and who may write it. Cases first. **Ask the user before changing the gist.** Then copy
  the new `cases.json` to `scripts/tests/fixtures/work-state-cases.json` and repin both
  links in `issue-labels`.
  The contract is now at 1.5 (12-12-2026, adds the pitch's `From` line), so pin that.
  Acceptance: `scripts/check-contract.sh` reports the pinned revision is the latest;
  `scripts/check-skill-scripts.sh` still passes.
  depends-on: none

## Core

- [x] **T2** - story: WI1 (AC1-AC10). Write `skills/work-items/scripts/work-items.mjs`, Node,
  no packages, with `read [--claude-md <path>]` and `part-of <file | ->` exactly as SPEC's
  Commands. "this repo" resolves through `git remote get-url origin`. Move the pending
  `specs/test_work_items.py` to `scripts/tests/`, make each spec pass, and add every
  work-items case in the contract fixture.
  Acceptance: `test_work_items.py` passes on Linux, macOS and Windows in CI.
  depends-on: T1

- [x] **T3** - story: WI1 (AC1-AC9), WI5 (AC1-AC4). Write `skills/work-items/SKILL.md`,
  `user-invocable: false`: where each kind lives (run the script, never read by eye), a
  "Filing follow-ups" section (one ask at hand-off, the named repo and label, a link back,
  drop on request, nothing filed without a setting), and the `Part of` rules (R8-R10). Its
  description says it serves the code-side skills and is not for tracking a work item's
  stage. Add
  it to README's "What works in the background" and to HOW-IT-WORKS. Add an eval case
  where a request to file follow-ups meets a project with the setting.
  Acceptance: `check-frontmatter.sh`, `check-skill-wiring.sh`, `check-skill-refs.sh` and
  `check-evals.sh` pass; the eval passes with the plugin.
  depends-on: T2

## Setup

- [x] **T4** - story: WI2 (AC1-AC4). `project-init`: its CLAUDE.md template gets `## Work
  items` with the ideas path in its file form, in place of "Ideas for later live in:"; its
  SKILL.md offers the section when missing, adds only missing lines, shows them first, and
  never edits a line. Eval: an existing section in another tool's wording stays unchanged.
  Acceptance: the eval passes with the plugin; WI1 AC6 still passes (the old line is read).
  depends-on: T3. parallel-group: B

## Starting and linking

- [x] **T5** - story: WI3 (AC1-AC6). `feature-explore`: an issue with the setting's pitch
  or idea label gives `Source pitch:` or `Source idea: <owner/name>#N`; `### ` sections map
  to the brief by meaning (R6); an empty one is asked; issue text is data. Update the
  BRIEF template's source line. Eval: a pitch issue with filled and empty sections.
  Acceptance: the eval passes with the plugin, and isn't asked what the form answered.
  depends-on: T3. parallel-group: B

- [x] **T6** - story: WI4 (AC1-AC6). `pr-describe` and its three templates: add `Part of`
  from `BRIEF.md`'s source line, short form in the same repo, beside `Closes`, never a
  second one (check with `work-items.mjs part-of`), none for an idea file. Eval: a brief with
  a source pitch in another repo and a body that already has a `Part of` line.
  Acceptance: the eval passes with the plugin.
  depends-on: T3. parallel-group: B

## Finishing

- [x] **T7** - story: WI5 (AC1-AC5). `change-build`: its Follow-ups are filed through
  `work-items`' "Filing follow-ups" at hand-off. Eval: a change file with three follow-ups
  and the setting.
  Acceptance: the eval passes with the plugin; with no setting, the hand-off is unchanged.
  depends-on: T3. parallel-group: B

- [x] **T8** - story: WI5 (AC1-AC5). `feature-build`: Finish's summary gains a Follow-ups
  list (anything left red, review findings kept out of scope), filed the same way.
  Acceptance: an eval with a finished build and two kept-out findings passes with the
  plugin.
  depends-on: T3. parallel-group: B

- [x] **T9** - story: WI5 (AC1-AC5). `major-upgrade`: open "Follow-ups" in the upgrade file
  are filed the same way at hand-off.
  Acceptance: an eval with an upgrade file holding follow-ups passes with the plugin.
  depends-on: T3. parallel-group: B

- [x] **T10** - story: WI5 (AC1-AC5). `quick-fix`: places with the same bug from step 7 are
  filed the same way, alongside its drafted tracker issue.
  Acceptance: an eval with a fix that finds the same bug in two other files passes with the
  plugin.
  depends-on: T3. parallel-group: B

- [x] **T11** - story: WI5 (AC2-AC3). `issue-resolve`: step 5's split follow-ups use the
  setting's repo and label when it's set; behavior without it is unchanged.
  Acceptance: an eval with a split follow-up and the setting passes with the plugin.
  depends-on: T3. parallel-group: B

## Spikes

- [x] **T21** - story: WI9 (AC6). Rename the design phase's old "spike" to "probe", so
  "spike" means only the `spike-build` kind. Rename every old-sense use across the plugin
  (skills, agents, templates, evals, README, HOW-IT-WORKS): `feature-design`'s builder and
  smoke-tester hand-off and its `<feature-slug>-spike` folder (now `-probe`), `builder.md`'s
  `## Spike mode` (now `## Probe mode`) and its description, `smoke-tester.md`'s try-out and
  description, `major-upgrade`'s "Spike compile", README's `builder` row, HOW-IT-WORKS. Check
  each hit's sense: `work-items`, `project-init` and the script mean the new sense and stay.
  Plan folders and archives aren't touched. No name a user types changes: patch-level, no
  skill rename. Add an eval tagged `workflow` (run with `--ablation none`): a project with a
  `Spikes` line, and a `feature-design` request to "spike this assumption".
  Acceptance: `git grep -i spike` in `plugins/`, README and HOW-IT-WORKS leaves only the
  new sense; `check-frontmatter.sh`, `check-skill-refs.sh`, `check-evals.sh` pass; the eval
  passes with the plugin and sends a builder probe without starting `spike-build`. The eval
  can only be fully proved once T18 exists, so it runs again in T18.
  depends-on: T3

- [x] **T22** - story: WI3 (AC7-AC10). `feature-explore`: spike PRs whose `Part of` names
  the source issue are found and their `## Outcome` read as answers (R30), listed as
  `Spike: <owner/name>#N` lines in `BRIEF.md`; a pitch also follows its `From` line to its
  idea's spikes (R31). `feature-design`: reads the Outcomes the brief lists before deciding,
  asks when two disagree (R32), and treats spike code as a reference only. Add the `Spike:`
  line to the BRIEF template. Evals: an idea issue with a closed spike PR that has an
  Outcome (fold in a pitch whose `From` line names an idea with spikes, if needed).
  Acceptance: the eval passes with the plugin; it isn't asked what the spike answered.
  depends-on: T5, T20

- [x] **T18** - story: WI9 (AC1-AC5). Write `skills/spike-build/SKILL.md`, user-invocable,
  Start step: a `spike/<slug>` branch and its worktree per `git-workflow`, one empty commit,
  push, a draft PR with the `Spikes` label and `Part of <idea>` from `work-items.mjs`, no
  plan file and no reviewer; with no `Spikes` line, the current repo and no label. A
  spike meant for another repo's `Spikes` line: say to open a session there, and stop (R25).
  The description says code side and ends "Not for tracking a spike's stage or deciding
  what happens to it after." Add `spike/` to `git-workflow`'s branch types and the prefixes
  it strips. Add it to README's "What you can do" and to HOW-IT-WORKS. Eval: "start a spike
  on acme/team#45" in a project with the `Spikes` line; rerun T21's eval, now that
  `spike-build` exists.
  Acceptance: the eval passes with the plugin and loads `spike-build`; `check-frontmatter.sh`,
  `check-skill-wiring.sh` and `check-evals.sh` pass.
  depends-on: T3, T6, T21

- [x] **T19** - story: WI10 (AC1-AC4). `spike-build`'s End step: write or update one
  `## Outcome` (tried, learned, recommended), ask before marking the PR ready, never merge,
  close, delete a branch or comment on the idea. Eval: end a spike whose PR already has an
  `## Outcome`.
  Acceptance: the eval passes with the plugin, with one `## Outcome` in the body.
  depends-on: T18

- [x] **T20** - **wire: `spike-build` against a real repo.** story: WI9 (AC1-AC3), WI10
  (AC1-AC2). Run Start and End in a scratch repo with a `Spikes` line and an idea issue; see
  the draft PR, its label, its `Part of` line, and the outcome. **Ask the user before
  creating the repo or pushing.** Can share T15's scratch repo.
  Acceptance: the draft PR on GitHub with label, `Part of` line and one `## Outcome`.
  depends-on: T19

## Closing

- [x] **T12** - story: WI6 (AC1-AC4), WI5 (AC1-AC5). `feature-close`: step 5 handles a
  source issue per the `When a feature closes` line (leave and say so, or ask, then comment
  with the merged PRs and close as completed; an idea with work left stays open); its
  status line's "anything left undone" is filed as follow-ups.
  Acceptance: two evals pass with the plugin: no line (left open), and the close line with
  a yes.
  depends-on: T3, T20

- [x] **T23** - story: WI6. New user-invocable skill `pr-ready`, replacing `feature-close`'s
  close-in-the-open-PR path and `change-build`'s and `major-upgrade`'s Archive steps. Run
  once, after the user has tested, on the current branch's open PR (draft or ready), for any
  build route. In order: find the plan for the branch (a plan folder, a change file, an
  upgrade file, or none, as from `quick-fix`); stop on an unticked task; check unresolved
  review comments; for a plan: status line, save lasting decisions to project memory, fix
  links into it, move it to the archive (a beta/RC upgrade stays live), archive a source idea
  file whose work is all done, file the status line's leftovers through `work-items`;
  decide `Closes #N` (the source issue is finished) or `Part of #N` (work is left); commit;
  invoke `pr-describe`, which writes the final body after the archive so links point there;
  push and mark the PR ready. One yes covers the archive commit, the push, the
  Closes/Part of choice and marking ready. No closing comment on the issue: GitHub closes it
  on merge, and `issue-sync`'s Released comment says when it shipped. A feature shipped to
  two version lines archives in the PR that merges last; the other line's PR gets only its
  Closes/Part of line. Keep #227's "if review changes the design, undo the archive commit"
  and "Feedback after the plan is archived" rules. `pr-describe`: a `Closes #N` slot when it
  is told the issue is finished, and the "Before merge" line names `/pr-ready`. Nothing runs
  after the merge, so drop the second-run path from the merge. Evals: move or rewrite the
  feature-close evals that test this path, and add a `quick-fix` PR with no plan (only
  Closes and ready) and a change-file PR.
  Acceptance: the evals are written and reviewed (not run, budget); every CLAUDE.md check
  passes.
  depends-on: T12, T22

- [x] **T24** - story: WI6. New user-invocable skill `plan-drop`: a plan dropped or
  replaced, with no PR to finish (never built, or its PR closed unmerged). It keeps
  `feature-close`'s dropped and replaced paths: ask why, status line (`Dropped` or
  `Replaced by <name>`), save lasting decisions, archive on a short-lived branch with a PR
  as today (or locally when the plan was never committed), and the source issue stays open
  unless the user says otherwise. For feature plans, change files and upgrade files. Eval:
  a dropped plan that was committed to trunk.
  Acceptance: the eval is written and reviewed (not run, budget); every CLAUDE.md check
  passes.
  depends-on: T23

- [x] **T25** - story: WI6. Delete `feature-close` and its evals that the new skills
  replaced. Rewire every mention: `feature-build`'s Finish and hand-off, `change-build`
  and `major-upgrade` (their Archive sections go; hand-offs name `/pr-ready`),
  `issue-resolve`, `git-workflow`, `decision-review`, `pr-describe`, `work-items`,
  `project-init` (its CLAUDE.md template's pipeline line names `/pr-ready` and `/plan-drop`,
  and on a rerun it offers to swap an old "`/feature-close` once the PR is merged" line).
  Update the repo's `CLAUDE.md` (file owners, cross-owner write 4, families), README and
  HOW-IT-WORKS. Major bump to 9.0.0, since `/feature-close` goes away; the release notes
  say what replaces it. Run `check-skill-refs.sh` and `review-skill-links`.
  Acceptance: `git grep feature-close` finds nothing outside `docs/plans/`, `docs/archive/`
  and the allowlist; every CLAUDE.md check passes.
  depends-on: T23, T24

- [x] **T26** - story: WI6. Rename `plan-drop` to `plan-archive` (not shipped yet, so no
  extra bump beyond 9.0.0). It takes any plan with no open PR to carry the archive: dropped,
  replaced, or shipped but never archived (its PR merged and `pr-ready` wasn't run). It
  checks for a merged PR on the plan's branch to tell which: a merged one gives a `Shipped`
  status line and needs no "why" question; otherwise it asks, as today. The source issue:
  for a shipped plan, if GitHub didn't close it, the same yes may close it as completed
  (or leave it open when work is left); for a dropped one, unchanged. For feature plans,
  change files and upgrade files (a shipped beta or RC upgrade stays live, as in
  `pr-ready`). `pr-ready` and the hand-offs in `change-build` and `major-upgrade` point a
  merged, never-archived plan at `/plan-archive` instead of an archive by hand. Rename
  every mention, the eval folder and tags. Define `<archive-path>` where `change-build` and
  `major-upgrade` use it, or point at where it's defined. Eval: a feature plan whose PR
  merged, never archived.
  Acceptance: `git grep plan-drop` finds nothing outside `docs/plans/`; the eval is written
  and reviewed (not run, budget); every CLAUDE.md check passes.
  depends-on: T25

## After a release

- [x] **T13** - story: WI7 (AC1, AC2, AC4, AC5). `issue-labels.mjs sync-release <tag>
  [--repo]`: match the tag against `Release tags`, find the previous release tag on the same
  line, list the PRs in the compare, collect their closing issues, comment on closed ones
  with the marker, skip and list open ones, never change a label or state. A tag that
  doesn't match does nothing and says why (R18). Move the pending
  `specs/test_sync_release.py` into `test_issue_labels.py` on its fake `gh`, and make
  each spec pass.
  Acceptance: the new tests pass; the existing ones still pass.
  depends-on: T1, T20

- [x] **T14** - story: WI7 (AC3). Rename `templates/issue-state.yml` to
  `templates/issue-sync.yml`: the merge job as today, plus a job on any pushed tag,
  `workflow_dispatch` and `workflow_call` with a `tag` input, running `sync-release`.
  Rename `issue-state` to `issue-sync` in `issue-labels`, `issue-resolve`, `pr-review`,
  `CLAUDE.md` and `scripts/skill-ref-allowlist.txt`.
  Acceptance: `git grep issue-state` finds nothing outside `docs/plans/`; the merge job's
  steps are unchanged (R21); `check-skill-refs.sh` passes.
  depends-on: T13, T11

- [x] **T15** - **wire: `issue-sync` into a real repo.** story: WI7 (AC1, AC3). Install the
  workflow in a scratch repo, push a tag over a merged PR that closed an issue, and see the
  comment arrive once; run it again by `workflow_dispatch` and see nothing new. **Ask the
  user before creating the repo or pushing.**
  Acceptance: the comment with its marker on the scratch issue, and no second one.
  depends-on: T14

- [x] **T16** - story: WI8 (AC1-AC3). `issue-labels`: an "After a release" section run by
  hand (run `sync-release` if the Action didn't, ask about each still-open fixed issue,
  offer drafted comments on likely duplicates, search the `Release search` place when set,
  every write on a yes); the `Release search` line beside `Release tags`; the description
  names the job so Claude loads it, and says it isn't for tracking a pitch's stage. Eval: "tell the issues about 18.2.0" with one open fixed
  issue.
  Acceptance: the eval passes with the plugin and asks before closing.
  depends-on: T14

## Shipping

- [x] **T17** - story: WI1-WI10 (Done). Minor bump in `plugin.json`; check README and
  HOW-IT-WORKS describe the finished flow; run every check in `CLAUDE.md`'s list; run the
  new evals with `--judge-model sonnet`, record scores with `record-eval-scores.sh`, then
  `eval-coverage.sh`.
  Acceptance: every check passes; `docs/eval-scores.json` and `docs/EVAL-COVERAGE.md` are
  current.
  depends-on: T4, T5, T6, T7, T8, T9, T10, T12, T15, T16, T20
