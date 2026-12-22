---
name: major-upgrade
description: >-
  Moves an Umbraco package to a new CMS major (for example 17 to 18): finds the breaking
  changes that hit it, writes an ordered checklist in `docs/upgrades/v<major>.md`, and works
  through it with the builder and reviewer agents. Use for "upgrade to Umbraco N", "support
  v18", a new major's beta or RC, moving from one RC to the next, or updating for another
  Umbraco product the package uses (Deploy, Forms, Commerce) that ships its new major, beta
  or RC. Not for minor or patch bumps.
user-invocable: true
argument-hint: <target CMS major, e.g. 18> [--task <n>]
---

# major-upgrade

> **After a compaction, run this skill again before going on.** Claude Code may keep only the
> start of a long skill, so later steps can be missing without any sign. Read any
> `references/` file you were working from again too.

> **Never open an image in this session,** not even to see what's there: no screenshot in
> `docs/upgrades/` and no docs image. A `smoke-tester` opens them and reports back in words.
> Every image you open stays in context for the rest of the upgrade.

A CMS major upgrade is the same features on a new base, so the `feature-explore` → `feature-design` →
`feature-plan` pipeline doesn't fit it, and it's far too big for `quick-fix`. This skill is its
own lane: it plans the upgrade from Umbraco's published breaking changes, then builds it with
the same builder → reviewer → smoke → commit gate as `feature-build`.

## Scope

- IN: one hop to one target major. Dependency and target framework bumps, code changes forced
  by breaking changes or removed obsolete APIs, the frontend's `@umbraco-cms/backoffice`
  bump, the package's own compatibility markers (version, dependency range, marketplace
  metadata, README), the package's own docs (inventory step 12), and the third-party
  dependency bumps the user picks from inventory step 10.
- OUT: new features, refactors the upgrade doesn't force, and dropping an older major the
  project still supports. Note those in the upgrade file's "Follow-ups" section instead.
  Releasing the upgraded package is also out of scope; it's the project's own release steps.

## Argument

`$ARGUMENTS` is the target major (`18`, `v18`). If empty, ask.

**First run or refresh?** If `docs/upgrades/v<major>.md` already exists, an earlier run
upgraded to a CMS release of this major, usually a beta or RC. This run is a **refresh**: move
to the newest CMS release of the major (the next RC, or the final release) and handle only
what changed since the release the file records. Skip to "Refresh" below. If the file doesn't
exist and the project already targets that major, say so and stop, unless the run is for
another product's new major (below). If the file targets the
major's final release and its PR is merged, or is open with every task ticked, its CI green
and no newer CMS release to move to, the upgrade is done. With the PR open, tell the user to run
`/pr-ready <PR number>` instead. With the PR already merged and the file never archived, tell the user to run
`/plan-archive docs/upgrades/v<major>.md`, which archives it in a small PR.

**Another Umbraco product's new major.** When a product the package uses (Deploy, Forms,
Commerce) ships its release for the major, the target is still the CMS major. If the upgrade
file exists, refresh it and re-check its blockers (Refresh step 3). If it doesn't, and the
project already targets the CMS major, write `docs/upgrades/v<major>.md` for the projects that
use that product only: its Preflight step 4 entry, then its new-major step as the inventory.
Then show the plan and build it as below.

## Preflight

1. **Current version.** Read the exact `Umbraco.Cms.*` version from `Directory.Packages.props`
   or the `.csproj` files, and `@umbraco-cms/backoffice` from the frontend's `package.json`
   if there is one. If projects disagree, stop and report it; fix that first. Other Umbraco
   products and the build tools have floors of their own: sort them with
   `umbraco-dependencies`' "More than one floor" and "Locked to the CMS".
2. **Which CMS release to target.** List the target major's releases:
   ```bash
   gh release list -R umbraco/Umbraco-CMS --limit 100 | grep "release-<major>\."
   ```
   Take the newest. If it's a beta or RC, that's the normal way to start: the package can
   ship its own pre-release against it, and a later run refreshes to the next RC and then the
   final release. Tell the user which release you'll target and record it in the upgrade
   file. If the major has no release yet, stop: there's nothing stable enough to build on.
3. **Is the hop allowed?** Use `umbraco-docs` to read the target major's breaking-changes
   page, `<major>/umbraco-cms/get-started/upgrading-and-migrating/version-specific.md`. Its
   "Preparation for Upgrade" section names the oldest version it upgrades from. If the project
   is older than that, stop: upgrade to the named version first (run this skill for that
   major), then come back. Before a major's final release, the docs often don't have this
   page yet. Say so, and ask the user to confirm the hop instead of assuming it's fine.
4. **Other Umbraco dependencies.** For every other Umbraco package the project depends on
   (Forms, Commerce, community packages), check NuGet for a release that supports the target
   release. For a pre-release target, check Umbraco's pre-release feed too
   (`umbraco-dependencies`' "A pre-release floor"). It's a blocker when it has no release for
   the target, or only on a feed the package's own release can't depend on (a MyGet-only
   pre-release when the package publishes to NuGet.org), or only as a pre-release when the
   target is the final release (Finish's "Stable release, stable dependencies"). Record each blocker in the file's
   "Blockers" with:
   - the feed it's on now and the feed it's needed on;
   - the projects that use it. Only their tasks wait; the rest of the upgrade goes ahead;
   - how to tell it has landed: the package and feed to check, at every Refresh and before
     each Build task;
   - its own new major: before the code that uses it moves to that major, whether now from
     a feed the build can reach or once it lands, find what that product's new major
     changed, as "Another Umbraco product" in `references/finding-breaks.md` says, and add
     what hits that code as inventory entries and tasks. A version bump alone misses changes
     that still compile.

   Ask before going on.
5. **Branch.** Read `git-workflow`'s "Umbraco packages and version tracking" section and the
   project's `CLAUDE.md` to see how it carries more than one major.
   - Branch-per-major: the new line (for example `v18/dev`) is cut from the current major's
     line. Check it doesn't already exist.
   - Single line: a short-lived branch such as `chore/upgrade-v18`.

   Confirm the working tree is clean, then **ask the user to confirm the branch name and its
   base before creating it**, and whether to push it and open a draft PR once the upgrade
   file is committed (see "Build").

## Inventory: write `docs/upgrades/v<major>.md`

Build the list of what has to change before touching code. Read `references/inventory.md` in
full and follow its 12 steps: they find the breaking changes, write the upgrade file with its
task list, and end by showing the user the plan. **The CMS repo is the source of truth for what
changed; the docs are a cross-check.** Never build before the user has said yes to the plan.

## Refresh: a newer release of the same major

When the upgrade file exists and a newer CMS release of its major is out (rc1 to rc2, or the
last RC to the final release), read `references/refresh.md` and follow it instead of the
inventory. Work on the same branch.

## Build

Commit the upgrade file on the new branch first, following the project's commit
conventions (`git-workflow`): for example `docs: add upgrade plan for v<major>`, or
`docs: refresh upgrade plan for <release>` on a refresh. If the user said yes to a draft PR
and none is open yet, push the branch and invoke `pr-describe --start` with the upgrade file,
as `git-workflow`'s "Draft PR while a build runs" says. Its `PR:` line goes at the top of the
file's "Log" section. Then, for each unchecked task, in order, dispatch one runner, as
`feature-build`'s "One runner per task" says, told to invoke `major-upgrade` with
`<major> --task <n>`, `<n>` being the task's place in the Tasks list. Its report, questions
and stops work as that section says.

With `--task <n>`, skip everything before the loop: the upgrade file, branch, site and any
draft PR already exist. Read the `Demo site:` and `PR:` lines from the file's "Log" section,
run the loop below for task `<n>` alone, and return `feature-build`'s runner report. Never
ask the user anything yourself; return a question instead.

The runner follows `feature-build`'s loop with these differences:

- **Build.** Give the `builder` the task text, the matching inventory entries (with their
  docs link or CMS PR), and the CMS release tag to read source at. Tell it to invoke
  `umbraco-cms-source` and `umbraco-docs` for the **target** major, not the current one.
  The same rule `umbraco-package-conventions` sets for public API applies here: if the
  upgrade forces a change to the package's own public API, proxy it with `[Obsolete]` where
  possible, and record it in the file's "Breaking changes for consumers" section when not.
- **Review.** Dispatch `reviewer` as usual, with the inventory entry as the task. No
  `#pragma warning disable` or `<NoWarn>` to silence a removed-API warning, and no skipped or
  weakened tests to get green. Either one is a `FAIL`.
  For a removal task from inventory step 9, give the reviewer the deprecation message that
  scheduled it, so a planned removal isn't flagged as an unproxied public API break. It
  still checks that nothing inside the package, its tests, or its demo site uses the removed
  code.
- **No task is too small for the gate.** A one-line refresh bump, or one already done in
  other repos, still goes builder then reviewer. A problem you spot yourself in a builder's
  diff goes to the task's `builder` as a finding, never into your own edit, and the reviewer
  then reviews the fixed diff.
- **Smoke.** Keep one demo site for the run, started as `feature-build`'s Preflight "Start
  the demo site once" step does, with its `Demo site:` line at the top of the upgrade file's
  "Log" section. Restart it after a task that changes server code, and give the line to each
  `builder` and `smoke-tester`. Dispatch a `smoke-tester` as `feature-build`'s "Smoke the
  real entry point" step does. Once the framework bump task lands and the site restarts on
  the target major, tell it the backoffice must load with the package's extensions
  registered, and to open every screen the package adds and read the browser console: an
  error from the package
  fails the smoke, and an "Umbraco Backoffice:" deprecation warning with the package as its
  origin comes back as a finding that becomes a task. Have it run the scenario for each
  subsystem the package extends (inventory step 2) once its task lands, and every cell of
  the "Host operations" table once the host product's bump lands, recording each result in
  its cell. An operation across two environments runs on the second demo site too.
- **Bugs the upgrade didn't cause.** A bug found during a task may also exist on older
  lines. Fix it in its own commit, apart from the upgrade work, so it can be ported later.
  Check whether it shows on every line the project still supports, not only the current
  major. The lines and their phases come from `change-backport`'s "Find the lines". For each
  line, use its demo site or the code at its head. Add the bug to the file's "Backport
  candidates" with yes, no, or unchecked for each line.
- **Commit, tick and log, in one call.** Run `feature-build`'s task-done script with
  `--file <upgrade file> --task <n>`, `<n>` being the task's place in the Tasks list, in
  place of `--plan`, as its step 6 says. It commits the task's code, ticks the task, adds its
  SHA and `--verified` to the "Log" section, adds each `--decision` (one the inventory left
  open) to "Decisions", and commits the file with its `-screens/` folder. `--push` only with
  a draft PR open.

## Finish

When every task is ticked, and before any pre-release of the package ships, read
`references/finish.md` and follow it. It covers the full test suite, stable dependencies for a
stable release, the smoke of a real upgrade, the screen comparison, fixes from older lines, the
whole-feature review, backports, the PR and its first CI run. If asked to ship a beta or RC
first, say which of these haven't run and run them; a green build and unit tests aren't Finish.

## Rules

- One major per run. A two-major jump is two runs, each ending green. Refreshing to a newer
  release of the same major is a run of its own, on the same branch and file.
- The CMS source at the target tag beats the docs, and both beat memory. Quote the tag or
  page behind every inventory entry.
- Never commit to the current major's line, or to `main`, without asking.
- A stable release of the package never ships with a pre-release dependency unless the
  user said yes to that dependency (Finish step 2).
- If a task still fails after `feature-build`'s rethink round, stop and report it with its
  findings. Don't work around a removed API by copying the CMS's old code into the package.

## Hand off

Report: current to target version (and the CMS release, if it's a pre-release), tasks done
and commits, open CMS PRs still waiting and what each would hit, what the upgrade smoke and
the screen comparison showed, third-party dependencies moved, any pre-release dependency
left and the yes behind it, any breaking changes for
consumers, the docs changed, the follow-ups (one line each), and the backport candidates with
the ones picked. Then the PR link and its CI result.

- **If another skill started this one**, return those, with the Follow-ups as drafts to
  file, and stop. That skill decides what runs next.
- **Otherwise**, offer `change-backport` for each picked backport once the PR merges, one run
  per change and target line. Now, without waiting for the merge, invoke `work-items` (Skill
  tool), follow "Filing follow-ups" for the Follow-ups, and if any were filed, write each issue's link beside its line in the
  upgrade file's Follow-ups, commit that and push it to the open PR (`git-workflow`), so it
  merges with the upgrade and `pr-ready` can tell what is filed.

When the docs live outside this repo, the upgrade file's "Docs" section is their hand-off:
show it, and say which docs copy was searched. If `CLAUDE.local.md` names a skill or command
on a `Submit docs with:` line, offer to run it with that section. Don't draft a PR to the
docs repo yourself; each docs repo has its own rules.

