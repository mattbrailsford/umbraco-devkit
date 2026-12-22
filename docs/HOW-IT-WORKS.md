# How it works

The ideas behind the devkit, for when you want more than the [README](../README.md) gives
you.

## How the skills connect

Code only changes through one of these flows, and all of them go through the
[builder/reviewer gate](#the-builderreviewer-gate) (`quick-fix` skips it for a text-only
change):

- **The pipeline**, `feature-explore` → `feature-design` → `feature-plan` →
  `feature-build`, for a feature or any change that needs a design.
- **`quick-fix`**, for a small fix of one concern. It hands over to `change-build` or the
  pipeline if the fix turns out bigger.
- **`change-build`**, for the size in between: a fix or small change across several files,
  where the way to do it is clear. It plans the change in one file,
  `docs/changes/<slug>.md`, asks once, then builds it task by task. It hands over to the
  pipeline if the change needs a design.
- **`major-upgrade`**, for moving to a new Umbraco major. It also lists the pages and
  screenshots of the package's own docs that the upgrade makes wrong.
- **`change-backport`**, for landing a change that's already merged on one version line on
  another.
- **`advisory-fix`**, for a confirmed security vulnerability. It follows the project's own
  security process from `CLAUDE.md`, puts the fix under [embargo](#plan-folders-branches-and-worktrees)
  so it can only reach the advisory's private fork, keeps every public word neutral, works out
  the affected and fixed versions, and times the release. Its notes live in the repo's `.git`
  folder, where no push can carry them.

Every other skill you run works around those flows and never builds a feature or fix itself:

- **Finds the work and routes it.** `investigate-bug` proves a bug's cause, then says which
  flow should fix it, naming the best fix and which release it fits. `issue-triage` and
  `issue-resolve` take one issue from new to a started fix. `issue-backlog` clears the whole
  tracker in one run that stops for you twice: once to approve each issue's approach (triage
  and investigation done together, one comment per issue), once to review the finished PRs.
  Between the stops it builds every approved fix on every supported version line, reviews
  community PRs with `pr-review`, and keeps labels in step without asking; a yes at the
  second stop merges every line of a fix, and a no sends it back.
  `issue-labels` keeps each issue's state label in step: it says which skill sets which
  label, and its `issue-sync` GitHub Action closes an issue the moment its fix merges, unless
  the PR is held back. When a release tag is pushed, the Action also writes one Released
  comment on each closed issue the release fixed, plus a release label if the project sets one. Its
  "After a release" step is the by-hand version: a dry run of that, a question about each fixed
  issue still open, and drafts for likely duplicates.
  `work-items` tells the skills where ideas, pitches, follow-ups and spikes live, from the
  `## Work items` section of `CLAUDE.md`, read by a script. `change-build`, `feature-build`,
  `major-upgrade`, `quick-fix`, `issue-resolve` and `pr-ready` hand it their follow-ups
  at the end, and it files them as issues in one yes. It adds a `Part of` line to a PR
  whose feature started from a pitch or idea issue; `feature-explore` can start from that
  issue instead of an idea file. Ideas and pitches can also live in another tracker: the PR
  then says `Part of AB#123`, and the devkit reads that item but never changes it.
- **Starts and ends a spike.** `spike-build` starts a team's spike: a `spike/` branch, worktree and draft PR with the
  Spikes label and a `Part of` line for its idea (when it has one), before any throwaway code. It skips the gate: no plan,
  no reviewer. Ending it writes one `## Outcome` on the PR and asks before marking it ready.
  Checking a design assumption is not a spike; `feature-design` does that with its
  own probe.
- **Reviews and explains it.** `pr-review` runs the same reviewer over a PR from outside the
  team, fixes small problems itself, links the issue it fixes, and merges it on your yes. `feature-interrogate` adversarially stress-tests a plan before it's built;
  `decision-review` pulls out what a human should look at after it's built — the same job,
  run at opposite ends of the pipeline. `pr-describe` writes the PR description, opening with
  the choices `decision-review` found that a reviewer should check, and
  `pr-demo` starts a PR on the demo site so you can click through it yourself.
  `markdown-preview` opens a plan file or folder in the browser, drawn by GitHub and
  refreshed as it changes; the planning steps offer it once they've written their file.
  You can comment on any line there and send the batch to Claude, which fixes the doc and
  replies on each comment.
  `dependency-review` sorts Dependabot PRs, security alerts, and out-of-date packages by what
  each touches, and hands chosen bumps to `quick-fix`.
- **Finishes the PR.** `pr-ready` runs once you've tested a build, on any route: it archives the plan, change file or upgrade file in the open PR, sets `Closes` or `Part of` for the source issue, has `pr-describe` write the final description, and marks the PR ready. Ask it to merge (`--merge`, or "mark it ready and merge it") and the same yes also merges the PR once its checks pass; it never offers otherwise.
- **Archives a plan with no open PR.** `plan-archive` archives a plan, change file or upgrade file that was dropped, replaced, or shipped without being archived. A merged PR gives a `Shipped` line with no question; otherwise it asks why. It opens a small PR for the move (or moves it locally if it was never committed). A dropped plan's source issue stays open unless you say otherwise; a shipped one's can be closed as completed.
- **Sets up and ships.** `project-init` prepares a project, `github-init` its first public
  repo, and `umbraco-marketplace` its Marketplace listing.
- **Learns from a session.** `skill-report` turns a mistake a skill should have caught into
  an issue on the devkit's tracker, which becomes an eval. `project-retro` handles the rest:
  a trap that's the project's own, or knowledge worth keeping even when nothing went wrong,
  saved to [project memory](#project-memory) instead.

You don't have to pick. Describe what you want and Claude picks the skill from its
description.

## One plan folder per feature

Each pipeline step owns one file in a per-feature folder, by default
`docs/plans/<feature-slug>/`. To use a different path (worktree-relative, or scoped to a
monorepo package), say so once in your project's `CLAUDE.md` and every step follows it.

| File | Owned by |
|---|---|
| `README.md` | `feature-explore` creates it; every step before `feature-build` updates its own line; `pr-ready` and `plan-archive` add a status line |
| `BRIEF.md` | `feature-explore` |
| `ARCHITECTURE.md`, `SPEC.md`, `mockups/`, `diagrams/` | `feature-design` |
| `STORIES.md`, `PLAN.md` | `feature-plan` (`feature-build` only ticks `PLAN.md`'s task checkboxes) |
| `DECISION-LOG.md` | every step appends |
| `BUILD-LOG.md`, `screenshots/` | `feature-build` (its `smoke-tester` agent takes the screenshots) |
| `PR-DESCRIPTION.md` | `pr-describe` |

Three rules make this work:

- **Re-entrant.** Re-run a step to refine its file. It never starts over.
- **One owner per file.** Two steps, or two sessions, never edit the same file, so there's
  nothing to merge-conflict over.
- **Stop, don't guess.** A step missing its input sends you back to the step that owns it.

Because every step reads its input from the plan folder, not the chat, you can `/clear` between
steps and lose nothing. Each hand-off suggests it, with the command to run next. The same goes
for a bug: `investigate-bug` puts its report on the tracker, so `issue-resolve <issue ID>` can
start fresh.

Review comments left in `markdown-preview` follow the same ownership. A comment on a file the
running step doesn't own is left for the step that does, and that step picks it up as input
the next time it runs. Comments are kept in the worktree's `.umbraco-devkit/` folder, which git ignores, never in the plan.
Before a step builds on a plan, or `pr-ready` or `plan-archive` archives one, it checks for unresolved
comments: one left for an earlier step sends you back to that step, and ones waiting on you
are raised in a single question.

Outside the feature folders, `feature-design` also owns `docs/mockups/starters/`: mockup
starters for a product's own screens (a Copilot sidebar, a flow editor) that the general
starters can't draw. One is saved only when a screen is both distinct and something features
keep landing on.

### Before a plan: ideas

Something worth doing later, but not being planned yet, goes in `docs/ideas/` as a loose note
and gets committed so the team can see it. No template and no status: ideas stay quick.
`feature-explore` can start from one, and the brief records which part of the idea it builds.
An idea can feed more than one feature. Everything refers to an idea by its file name alone,
never its path, so it can move to the archive without breaking anything. Plans work the same
way: a plan's folder name is its name, and other plans refer to it by that.

### When a plan closes

Once you've tested a feature, run `pr-ready` while its PR is still open. It archives the
plan in the PR itself, so there's no second PR to review, and trunk only gets the move if
the feature merges. It sets `Closes` or `Part of` for the source issue, has `pr-describe`
write the final description, and marks a draft ready (add `--merge` to merge it too). GitHub
closes the issue when the PR merges, so nothing runs after the merge. If review then shows the
design has to change, the archive commit is undone and the plan is live again.

If the plan is dropped or replaced and no PR is left to finish, or its PR merged without
`pr-ready` having run, run `plan-archive`. A merged PR gives a `Shipped` line; otherwise it asks
why, records it, and opens a small PR for the move (or moves it locally if it was never
committed). A dropped plan's source issue stays open unless you say otherwise; a shipped one's
can be closed as completed.

Both move the folder to `docs/archive/plans/<feature-slug>/`. `change-build` and `major-upgrade`
files move the same way, through `pr-ready`: a change file into `docs/archive/changes/`, an
upgrade file into `docs/archive/upgrades/`. This keeps the plans folder to live work, so an active
plan is easy to find, and Claude doesn't mistake an old design for the current one.

Before the move, they add one status line to the folder's `README.md` (shipped, dropped, or
replaced), and copy any decision that outlives the feature into project memory or a
nested `CLAUDE.md`. If the plan started from an idea and nothing in it is left to do, the idea
moves to `docs/archive/ideas/` too. Code never links to repo files or memory: a comment gives its reason
itself. `CLAUDE.md` files and memory link to each other, never into a plan or the archive. So
nothing breaks when a plan moves, and the reviewer flags a new link that would.

## The builder/reviewer gate

`feature-build` hands each task in `PLAN.md` to a `builder` agent, then a `reviewer` agent
checks the change. The reviewer has no edit tools on purpose: it can only read, run the build
and tests, and return `PASS` or `FAIL`. A reviewer that could patch its own findings would
stop being a gate. Once every task is built, one more review covers the whole branch, to
catch problems that build up across tasks.

Each task runs inside its own runner agent, which starts the builder, reviewer and smoke
tester for that task and reports back in a few lines. The session you talk to only keeps
those reports, so it stays small however long the plan is, and a question a task raises still
comes back to you there.

Between the builder and the reviewer, a script runs cheap checks a reviewer shouldn't spend a
round on: a file that isn't UTF-8, a code comment linking into a plan folder, `unsafeHTML`
with nothing sanitizing it, a new file git doesn't track. Others catch shortcuts to a green
build: a test switched off, a warning suppressed with no reason, an empty `catch`, a fixed
wait in a test. A finding goes straight back to the builder. One the builder can't fix, it
keeps with a reason, and the reviewer judges it. The checks live in the plugin's `checks/` folder, one file each. A project adds its
own in `.claude/checks/`, and turns one off in `.claude/checks/config.json`.

Neither step rests on the session remembering it. The reviewer records its verdict along with
the exact code it read, and the script that commits a task refuses if there's no `PASS`, if
the code changed since, or if a check still finds something. Skipping the review on purpose
takes a reason, and the reason goes in the build log.

A builder that thinks a finding is wrong can dispute it with evidence instead of changing
working code. The reviewer checks the evidence and settles it.

A failed task goes back to the same builder, and the next review looks only at what that
round changed, plus whether the old findings were fixed. Reviewing the whole task every round
mostly turns up older code and the loop never settles. After three failed rounds, the builder
is told to rethink the approach instead of patching again; if that fails too, the build
stops and reports.

After a pass, a `smoke-tester` agent runs the change through the real entry point (an e2e
test or the demo site) and takes the screenshots for the PR. It looks at every image and
reports back in words, so the session running the build stays small: that session runs every
task, and whatever it reads stays in its context until the build ends. The builder and
reviewer keep their reports short for the same reason.

The build starts the demo site once, before the first task, and notes it at the top of
`BUILD-LOG.md`. Every builder and smoke-tester uses that one site instead of starting its
own, and it restarts only after a task changes server code. When a site won't serve the
change, the smoke-tester restarts it once and then reports, rather than rebuilding in a loop.

The same agent works for `feature-design`. When a design rests on how something outside the
package behaves (a CMS picker in a new place, when a notification fires, what an API
returns), a `builder` writes a throwaway probe on the demo site and the `smoke-tester` tries
it before the plan depends on it. Design only reads their short reports.

`quick-fix` uses the same reviewer for small fixes. `change-build` uses the whole gate for a
change planned in one file. `major-upgrade` uses the whole gate for
a move to a new Umbraco major: it lists the breaking changes that hit the project in
`docs/upgrades/v<major>.md`, then builds that list task by task, green at every commit.

## Project memory

Some facts don't belong in a feature's plan folder or in `CLAUDE.md` forever. `project-init`
sets up `.claude/memory/` for those:

- **`decision`**: a standing project-wide decision.
- **`gotcha`**: a repeatable mistake, so the next build doesn't repeat it. `feature-build` and
  `quick-fix` save one after a reviewer finding; `investigate-bug` saves one after a proven
  bug; `project-retro` catches whatever a session left uncaptured.
- **`reference`**: a pointer to an outside system.

A convention for one folder still goes in a `CLAUDE.md` in that folder. The reviewer reads
the nearest one on every task. `.claude/memory/README.md`, created by `project-init`, explains the
format.

## Plan folders, branches, and worktrees

These solve different problems. A worktree keeps two features' *files* apart. A plan folder
keeps a feature's *decisions* together. Because each plan folder has its own path, they never
collide, with or without worktrees.

`feature-explore`, `feature-design`, and `feature-plan` never touch git. A feature you explore and then
drop costs nothing. `feature-build` is where git comes in: on the first build, it asks
before committing the plan folder to your trunk branch, then cuts a branch or worktree named
after the feature. The plan ends up in the feature branch's history because it was committed
just before the branch was cut. If the session already started in a worktree made for the
feature (by you, a script or another tool), it commits the plan there instead and cuts
nothing, so worktrees are never nested. `git-workflow`'s "Branch/worktree per feature" section has
the full reasoning.

In the same question, it asks to push the branch and open a draft PR. `change-build` and
`major-upgrade` ask the same when they cut their branch. The draft starts short: what the work
is, and a link to its task list on the branch. The build pushes after each task, so the ticks
show up as it goes. Before each task it reads new comments on the draft; one that asks for a
change stops the build until you answer. At the end, `pr-describe` writes the full
description. The PR stays a draft until you mark it ready. `git-workflow`'s "Draft PR while a
build runs" has the details.

Every skill asks before it commits to trunk, but a skill is advice Claude can miss. The
plugin's `trunk-gate` hook backs it up. Before any commit, merge, or push that lands on a
protected branch (`main`, `master`, the remote's default branch, `support/*`, `vN/main`,
`vN/dev`), Claude Code itself asks you. A force-push or delete of one is blocked outright. So
the trunk commit `feature-build` makes can ask twice: once in chat, once from the hook. A
project that doesn't want it sets `UMBRACO_DEVKIT_TRUNK_GATE=off` in the `env` block of its
`.claude/settings.json`.

A security fix needs a stronger guard: it must not reach a public remote until the advisory is
published. An embargo, keyed by the advisory's GHSA id, marks the branches that hold the fix.
It lives in the repo's local git config, so it's never committed and covers every worktree.

```bash
node <plugin>/hooks/embargo.mjs add GHSA-xxxx-xxxx-xxxx --branch v18/hotfix/x --branch v17/hotfix/x --ticket SEC-123
node <plugin>/hooks/embargo.mjs status
git embargo lift                                       # a person lifts it, once approved
```

`add` sets up the `git embargo` shortcut in the repo. `lift` shows what the embargo protects
and asks you to type its id, at your own terminal: it won't run without one, and the hook
stops Claude running it, so lifting stays a human step. Once no embargo is left, it removes the
guard and the shortcut. By hand, `git config --remove-section devkit-embargo.<id>` does the
same.

The only remote allowed to receive the fix is the advisory's private fork. GitHub names it after
the repo and the id (`<owner>/<repo>-ghsa-xxxx-xxxx-xxxx`), so the guard works it out from the
id and the repo's own remotes. Nothing else needs setting, and nothing can widen it. With no
private fork (the code and the tracker live in different places), key the embargo by the
internal ticket instead, and nothing can be pushed until you lift it.

Two guards read it, and both block instead of asking, since one quick "yes" would publish the
fix:

- The `embargo-gate` hook stops Claude from pushing the fix, or any branch holding it (merged,
  cherry-picked or reworded), anywhere but the private fork, and from opening a public PR with
  it. It also stops Claude from lifting the embargo.
- A git `pre-push` hook, which `add` installs, stops the same push from a terminal or editor.
  It isn't installed when the repo already has its own pre-push hook or sets `core.hooksPath`;
  `add` says so.

Both also read the words that go public with the fix: commit, tag and merge messages, new
branch and tag names, PR and issue text, and the messages of pushed commits, even to the
private fork, since its commits go public later. An advisory id (any GHSA or CVE id, the
embargo's key or its `--ticket`) is blocked. Words that point at a security fix
("vulnerability", "bypass", "XSS") get a question from the hook and a warning from `pre-push`,
because plain fixes use them too. Neither can spot a vague hint, so neutral wording is still
on whoever writes the message.

`git push --no-verify` skips the pre-push hook, so the guard catches mistakes, not someone set
on getting round it.

## Building on top

The devkit stops where most projects start to differ. As a project grows, it usually
needs:

- **A release pipeline.** Release branches, changelogs, multi-product manifests. Each
  project's release steps live in that project, not here.
- **Branch cleanup automation.** `feature-build` already cuts a branch per feature. A project
  can add its own `WorktreeCreate`/`WorktreeRemove` hooks for naming, copying local files,
  and cleaning up after merge.
- **Project-specific scaffolding.** Every non-trivial project ends up with a few of these.

Add them when the need shows up, not on day one.
