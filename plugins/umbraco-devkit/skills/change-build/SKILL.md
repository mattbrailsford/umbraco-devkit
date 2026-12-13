---
name: change-build
description: >-
  Plans and builds a medium-sized change in one file, `docs/changes/<slug>.md`: a fix or
  small enhancement too big for `quick-fix` but with no real design to do. Writes the
  problem, cause, approach and a short task list, gets one yes, then builds each task with
  the builder and reviewer agents and opens the PR. Use for a fix across several files, a
  fix that needs a few tests, or a small addition to existing behavior. Hands over to
  `feature-explore` when the change needs a design.
user-invocable: true
argument-hint: <describe the change, or a change slug to resume> [--task <n>]
---

# change-build

The middle lane. `quick-fix` makes one small edit in place. The `feature-*` pipeline writes
a brief, a design and a plan before any code. Most work sits between the two: the cause is
known, the way to fix it is clear, but it touches several files and needs a few tests. This
skill plans that work in one file and builds it through the same gate as `feature-build`.

## Scope

- IN: one change whose approach is clear, or needs at most one choice the user can answer
  in a line. Usually two to five tasks. Bug fixes across several files, a fix that needs
  more than one new test, a small addition to an existing screen or endpoint, a refactor a
  fix depends on.
- OUT: anything the size test below sends elsewhere. Release steps, CMS majors
  (`major-upgrade`), and porting to another version line (`change-backport`).

## Argument

`$ARGUMENTS` is one of:

- A description of the change in the user's words.
- Starting material from another skill: a tracker issue with its triage findings, an
  `investigate-bug` report, or a fix `quick-fix` found too big. Use what it already says;
  ask only about what's missing.
- A slug, or nothing on a branch named for one: resume the change file that matches (see
  "Finding the file"). With every task ticked and the PR's full description written, go to
  "Archive".

If it's empty and no file matches the branch, ask what the change is.

## Where this writes

- **Owns:** `docs/changes/<slug>.md` and, when a task changes a screen,
  `docs/changes/<slug>-screens/`. If the project's `CLAUDE.md` sets a different docs path for
  plans, put `changes/` next to its plans folder instead.
- **Finding the file:** strip the branch's `vN/` and type prefix (`fix/`, `feat/`), as
  `CLAUDE.md`'s "Finding the current feature's plan folder" rule does, and look for
  `docs/changes/<remainder>.md`.
- Code never links to the file, and the file names plans and ideas by name, never by path,
  so archiving it breaks nothing.

## Size test

Read the code the change touches before deciding. Then pick the first that fits:

1. **Security hole.** The change fixes what `issue-triage`'s Security reports section counts
   as a vulnerability: stop before writing the change file or touching git, and follow that
   section. A change file, branch or PR describing it is public before sites are patched.
2. **Cause unknown.** A bug where nobody can say what causes it: stop and hand off to
   `investigate-bug`. A plan built on a guessed cause fixes the wrong thing.
3. **Fits `quick-fix`.** One concern, about 20 lines, at most one new test, nothing for a
   reviewer to weigh up: hand off to `quick-fix`. Don't write a change file for it.
4. **Needs a design.** Any one of these is a hard stop, not a judgment call:
   - A new screen, dialog, workspace or section, or a change to an existing screen big
     enough that someone should see a mockup first. Adding one field, button or column to
     an existing screen is fine.
   - A new entity, table or migration, or a change to stored data.
   - A breaking change to public API or a manifest `alias`. An addition, or a change made
     safe by an `[Obsolete]` proxy as `umbraco-package-conventions` describes, is fine.
   - More than one real design choice, or a choice the user can't answer in one line.
   - More than about five tasks.

   Hand off to `feature-explore` with what you've gathered as its starting material: the
   problem, the cause, the repro, and the code you read.
5. **Otherwise**, it's this skill's. Go on.

Say which one you picked, and why, in one line.

## Plan: write the change file

1. **Check the tree.** Confirm the working tree is clean and you're on the project's trunk
   (see `CLAUDE.md`'s Feature workflow section). If not, stop and report. Pick a short,
   kebab-case slug.
2. **Write the file** from `templates/change.md`:
   - **Problem:** what's wrong or missing, for whom, in the user's terms.
   - **Repro**, for a bug: the steps or test that show it, through the real entry point
     (`feature-build`'s "Smoke the real entry point" lists them). Write one if none was given.
   - **Cause**, for a bug: where it lives, the layer that produces the bad value or makes the
     wrong call, not the line that throws. Grep for other places with the same cause, as
     `quick-fix` step 7 does, and list them. Fix them in this change if they share the fix;
     else they go under Follow-ups.
   - **Approach:** one short paragraph. What changes and where, and why this way over the
     obvious other way.
   - **Tasks:** an ordered checklist, each task one commit that leaves the build green. A
     task that changes a screen says which screen and its click path.
   - **Out of scope:** what this change won't do, so the reviewer doesn't flag it as
     missing.
3. **Ask once, up front.** Put the one open choice, if there is one, into the same message
   that shows the file, with the options and your recommendation. Offer the file as
   `markdown-preview` says to. Say that on a yes you'll push the branch and open a draft PR
   once the file is committed. Wait for a yes on the whole file. This is the only stop
   before the PR.

   When the starting material already approves the approach and says "push the branch and
   open draft PRs: yes", that is this yes: write the file and go straight to Build. If the
   file departs from the approved approach, or leaves a choice open, ask about that only.

   If the answer or the reading so far shows the change fails the size test, stop there and
   hand off as the size test says. The file isn't committed yet: pass its content on, and
   ask before deleting it.

## Build

1. **Branch.** Create a short-lived branch off trunk, named by `git-workflow`'s branch
   naming with the slug as its slug (`fix/<slug>`, `feat/<slug>`, or the project's `vN/`
   form). Use the project's `WorktreeCreate` hook if it has one, as `feature-build`'s
   Preflight step 4 does. Already in a worktree made for this change (its git dir differs
   from the common git dir, the branch isn't trunk, and its name with the `vN/` and type
   prefix stripped is exactly `<slug>`)? Use it and cut nothing, as `git-workflow`'s
   "Already in a worktree made for this work" says. A linked worktree on any other branch:
   stop and ask. Commit the change file
   there first: `docs: add change plan for <slug>`. Nothing goes on trunk.
   Then, if the user said yes to it, push the branch and invoke `pr-describe --start` with the
   change file, as `git-workflow`'s "Draft PR while a build runs" says. Its `PR:` line goes at
   the top of the file's Log section.
2. **Start the demo site once**, if there is one, as `feature-build`'s Preflight steps 6 and
   7 do. Its `Demo site:` line goes at the top of the file's Log section.
3. For each unchecked task, in order, dispatch one runner, as `feature-build`'s "One runner
   per task" says, told to invoke `change-build` with `<slug> --task <n>`, `<n>` being the
   task's place in the Tasks list. Its report, questions and stops work as that section
   says. A "too big" or "security hole" stop comes back as stopped, and this session does
   the hand-off below. The runner follows `feature-build`'s loop (build, pre-review checks,
   review, recurse, smoke, commit), with these differences:
   - **Build.** Give the `builder` the task text and the file's Problem, Repro, Cause and
     Approach in place of `ARCHITECTURE.md` and `SPEC.md`.
   - **Review.** Give the `reviewer` the same sections, and the Out of scope list.
   - **Commit, tick and log, in one call.** Run `feature-build`'s task-done script with
     `--file <change file> --task <n>`, `<n>` being the task's place in the Tasks list, in
     place of `--plan`, as its step 6 says. It commits the task's code, ticks the task, adds
     its SHA and `--verified` to the Log, adds each `--decision` to Decisions, and commits the
     file with its `-screens/` folder. A `--decision` is a choice the builder made that the
     file left open, with who decided: `(change-build, task 2, agent)`. `--push` only with a
     draft PR open.
   - **Too big after all.** If a task runs into one of the size test's hard stops, or the
     reviewer's findings show the approach is wrong, stop. Commit nothing more. Report what
     was built, and hand off to `feature-explore` with the change file as its starting
     material. The branch stays as it is for the user to decide.
   - **A security hole after all.** If a task or the reviewer shows the change fixes a
     vulnerability, stop the same way: commit nothing more, push nothing, and follow the size
     test's Security hole step. Say what's already committed on the branch. If a draft PR is
     open, say so first: it's public, and the user decides whether to close it.

### Running one task (`--task <n>`)

With `--task <n>`, skip the Plan and Build steps 1 and 2: the branch, the site and any draft
PR already exist. Read the `Demo site:` and `PR:` lines from the file's Log section, run
step 3's loop for task `<n>` alone, and return `feature-build`'s runner report. Never ask the
user anything yourself; return a question instead.

## Finish

1. Run the full test suite. Run the Repro through the real entry point and see it pass.
2. Run `feature-build`'s whole-feature review, with the change file as the design and its
   Decisions section in place of `DECISION-LOG.md`.
3. Stop the demo site.
4. Invoke `pr-describe` with the change file's path. Don't write the PR body yourself. It
   fills in the draft PR if one is open; the user marks it ready. Tell them to run
   `/change-build <slug>` once they've tested it, to archive the change file in the same PR.
5. Offer the "Other version lines" step from `issue-resolve`'s "Closing the loop" if the
   project supports more than one line.

## Archive

Once the user has tested the change, move the file out of `docs/changes/` so that folder holds
only live work. Do it on the PR's branch while the PR is open, or in a PR of its own if it has
already merged. Follow `feature-close`'s Preflight from step 2, then its "Close each plan"
steps, with the change file in place of a plan folder:

- The status line goes at the top of the change file, under its title.
- Step 2 reads the file's Decisions section.
- Open Follow-ups: a Follow-ups line with no issue link is still open. File them through
  `work-items`' Filing follow-ups (or list them when it files nothing), write the links into
  the file, and commit them with the archive move.
- The file moves to `<archive-path>/changes/<slug>.md`, and its screenshots folder with it.

## Rules

- One change per run, one change file per change.
- The size test runs before the file is written, and again whenever a task finds something
  new. Never shrink the fix to stay in this lane; hand off instead.
- Builder writes code, reviewer gates it, this skill owns the change file. Never edit code
  here yourself, even one line.
- Never commit to trunk. Pushing and opening the PR follow `git-workflow`.

## Hand off

Report the change file, tasks done with their commits, what the Repro showed, the review
verdict, and the PR link. List the Follow-ups, one line each.

- **If another skill started this one**, return those, with the Follow-ups as drafts to
  file, and stop. That skill decides what runs next.
- **Otherwise**, tell the user to run `/change-build <slug>` once they've tested it, which
  runs Archive in the open PR. Invoke `work-items` (Skill
  tool), follow "Filing follow-ups" for the Follow-ups, and if any were filed, write each
  issue's link beside its line in the change file's Follow-ups, commit that on the change's branch and push it to the open PR
  (`git-workflow`), so it merges with the change and Archive can tell what is filed.
