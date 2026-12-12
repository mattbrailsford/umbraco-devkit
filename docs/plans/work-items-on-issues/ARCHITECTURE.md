# Architecture: Work items on GitHub issues

A new background skill, `work-items`, reads the project's `## Work items` section through a
small script and tells the other skills where ideas, pitches and follow-ups live. The skills
that start, describe, finish and close work ask it, and `issue-labels`' Action, renamed
`issue-sync`, posts the "Released" comment when a release tag lands. A second new skill,
`spike-build`, starts and ends a spike on the code side: branch, worktree, throwaway code and
a draft PR. What each one does: SPEC.

![Work item flow](./diagrams/work-item-flow.svg)

> [!IMPORTANT]
> **9 guesses need your OK.**
>
> 1. `work-items` ships a script, `work-items.mjs`, that parses the section and the
>    `Part of` lines. Skills run it instead of reading the section by eye, and CI runs the
>    contract's cases through it, as `issue-labels.mjs` does today.\
>    *If not:* the rules live as prose in the skill, with no tests behind them.
> 2. The close choice goes in `## Work items` as an extra line. Where else to search after a
>    release goes in `## Issue tracker`, beside `Release tags`, because `issue-labels` owns
>    that section and the release step. Brief guess 1 put both in `## Work items`.\
>    *If not:* both go in `## Work items`, and `work-items.mjs` has to serve `issue-labels`.
> 3. A tracker issue being fixed still gets `Closes #N`. Only a work item (an idea or pitch
>    issue named in `BRIEF.md`) gets `Part of`. A PR can carry both.\
>    *If not:* one line style for everything, which breaks the work state contract's
>    "ready to ship" closing.
> 4. You run the after-release step by asking in chat ("tell the issues about 18.2.0").
>    `issue-labels` stays a background skill, and its description names this job so Claude
>    loads it.\
>    *If not:* a typed command, which means a new user-invocable skill.
> 5. `feature-build`'s Finish summary gains a Follow-ups list (anything left red, review
>    findings kept out of scope), so it has something to file. Today it has none.\
>    *If not:* `feature-build` is dropped from change 6, and its loose ends stay in the
>    summary.
> 6. `issue-sync` runs on any pushed tag, plus `workflow_dispatch` and `workflow_call`. A
>    tag pushed with the built-in `GITHUB_TOKEN` starts no workflow (GitHub's docs on that
>    token; not tried here), so a pipeline that tags that way calls the workflow itself.\
>    *If not:* a `release: published` trigger, which misses teams that only tag.
> 7. The session writes a spike's code with the person, as a conversation. No `builder`, no
>    `reviewer`: a spike has no task list and no gate.\
>    *If not:* `spike-build` sends each try to a `builder` in spike mode.
> 8. `spike-build` writes `## Outcome` only when the PR has none, and otherwise updates the
>    one there, since a tracking tool may write it too.\
>    *If not:* it always adds its own, and a PR can end up with two.
> 9. `spike-build` marks the PR ready, meaning "there is a result", only on the person's yes
>    after the outcome is written.\
>    *If not:* it marks it ready on its own once the outcome is written.

## Decisions

- **The contract leads.** The three formats, the "When a feature closes" line and the
  "Released" comment go into a new version of the Work state contract, cases first. The
  devkit copies its cases and tests against them, as it does for the state labels.
- **One new skill, `work-items`**, not rules spread over each skill. Every skill asks it, so
  "files or issues" is decided in one place. It's a background skill (`user-invocable:
  false`), named for its subject, as `issue-labels` is.
- **Files stay the default, and the old setting still works.** With no `## Work items`
  section, ideas come from the old `Ideas for later live in:` line, then `docs/ideas/`.
  Follow-ups stay where each skill puts them today.
- **The devkit never rewrites a line it didn't write.** `project-init` adds missing lines
  only. Another tool may own the section and keep it in step; extra lines don't upset a
  reader that checks only for its own lines (checked against one such reader's parser).
- **One Action for merge and release, renamed `issue-sync`.** One install, one token, one
  script. No team runs `issue-state` yet, so the rename costs nothing. Its scope stays
  "copy what already happened on GitHub onto the issue".
- **The Action never decides.** It comments on closed issues only. An issue still open, a
  possible duplicate, and the other tracker are the by-hand step's, each on a yes.
- **The release step finds issues through merged PRs**, not commit messages: the PRs in the
  compare between this release tag and the last one on the same line, then each PR's
  closing issues.
- **No pitch closing after a release.** The tracking tool owns it: it can see every repo.
- **`spike-build` is a skill the person runs**, named noun then verb like `feature-build`,
  starting a `spike` family. Not plain `spike`, which a tracking tool may also have.
- **A spike is made the project's way.** The branch is `spike/<slug>` under `git-workflow`'s
  naming, in a worktree where `git-workflow` puts them. One empty commit goes first, since
  GitHub can't open a PR with no commits.
- **A spike for another repo is started from that repo.** When the `Spikes` line names a
  repo other than the current one and the spike isn't for this repo's code, `spike-build`
  says to open a session in a clone of that repo and stops. Worktrees stay inside the repo
  they belong to, and the devkit runs there like anywhere else.
- **Every new or changed skill says which side it's on.** `spike-build` says it's the code
  side and ends "Not for tracking a spike's stage or deciding what happens to it after."
  `work-items` and `issue-labels` say the same of their own jobs.

## What changes

**The plugin: `plugins/umbraco-devkit/`**

```text
skills/
  work-items/
    SKILL.md                    new: where each kind lives, filing follow-ups, Part of lines
    scripts/work-items.mjs      new: read the section (Spikes too), find Part of lines; Node
  spike-build/SKILL.md          new: start a spike, end it with an Outcome, never merge
  git-workflow/SKILL.md         spike/ among the branch types
  feature-explore/SKILL.md      issue-form mapping, Source pitch: line, issue as an idea, Spike: lines
  feature-design/SKILL.md       reads the Outcome of each spike the brief lists
  pr-describe/
    SKILL.md                    adds Part of from BRIEF.md's source line, keeps one already there
    templates/pr-start.md       Part of line beside Closes
    templates/pr-plain.md       the same
    templates/pr-description.md the same
  feature-close/SKILL.md        step 5: a source issue, left open or closed per setting
  feature-build/SKILL.md        Finish: Follow-ups list, filed through work-items
  change-build/SKILL.md         Follow-ups filed through work-items
  major-upgrade/SKILL.md        the same
  quick-fix/SKILL.md            "same bug elsewhere" filed through work-items
  issue-resolve/SKILL.md        follow-ups use the setting's repo and label when set
  project-init/
    SKILL.md                    offers the section; adds only missing lines
    templates/CLAUDE.md         ## Work items replaces "Ideas for later live in:"
  issue-labels/
    SKILL.md                    After a release; issue-sync; Release search line
    scripts/issue-labels.mjs    sync-release <tag>
    templates/issue-sync.yml    renamed from issue-state.yml; merge and tag jobs
  pr-review/SKILL.md            issue-state → issue-sync
.claude-plugin/plugin.json      minor bump: two new skills
evals/<case>/                   one or more per changed skill, tagged workflow
```

**This repo, outside the plugin**

```text
scripts/tests/
  test_work_items.py                  new: the contract's cases through work-items.mjs
  test_issue_labels.py                sync-release cases
  fixtures/work-state-cases.json      the new contract version's cases
scripts/skill-ref-allowlist.txt       issue-state → issue-sync
README.md                             spike-build under "What you can do", work-items under
                                      "What works in the background"
docs/HOW-IT-WORKS.md                  work items on issues; spikes; issue-sync
CLAUDE.md                             Goals: issue-state → issue-sync
```

- **The contract gist:** a new version with the three formats, the `Spikes` line, the "When
  a feature closes" line, and the "Released" row's writer, cases first.

Not touched: hooks (no event to catch: follow-ups are filed at hand-off, releases in the
Action), `checks/` (nothing about built code), the agents (they never write to the tracker),
`issue-triage` and `issue-backlog` (bugs and requests, not work items), the `builder`'s spike
mode (it still checks one design assumption for `feature-design`; `spike-build` is separate).
