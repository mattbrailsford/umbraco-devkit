---
name: feature-build
description: >-
  Builds a feature's PLAN.md task by task: a builder subagent implements, a reviewer
  subagent gates, and each task commits only on pass. Use once feature-plan has an ordered
  task list and it's time to write code.
user-invocable: true
argument-hint: "[feature slug or plan folder path, optional] [--task T<n>]"
---

# feature-build

> **After a compaction, run this skill again before going on.** Claude Code may keep only the
> start of a long skill, so later steps can be missing without any sign. Read any
> `references/` file you were working from again too.

> **Never open an image in this session,** not even to see what's there: no mockup and no
> screenshot. A `smoke-tester` opens them and reports back in words. Every image you open stays
> in context for the rest of the build.

> 🎯 **Design for change.** Each task's diff should be small, local, and behind a stable
> seam. The reviewer fails work that couples modules or bloats blast radius; the builder
> should pre-empt that.

Execute the task checklist in a feature's plan folder, one task at a time. You are the
orchestrator. You do **not** write or review feature code yourself. You dispatch to the
`builder` and `reviewer` subagents and gate on their verdicts.

**On the gate granularity:** review runs before every commit, not once at the end, so a bad
task is caught before it compounds into the next. This is the default, not optional. It
doesn't replace the whole-feature review (see "Finish"); the two catch different things.

## Scope

- IN: build each unchecked task, get it through review, commit it.
- OUT: planning, writing the task list, authoring specs — this **consumes** a plan, it
  doesn't author one.

## Preflight

1. Resolve the plan folder: the path or feature slug given in the argument; else, if the
   current branch/worktree name matches a plan folder under the project's convention (see
   `CLAUDE.md`'s "Finding the current feature's plan folder" rule; the normal case when
   resuming), use that match; else **stop and ask**. Don't guess. Its name is the feature slug
   used below for the branch/worktree.
2. Read `PLAN.md`. It must be a checklist (`- [ ]` / `- [x]`). If it has no checkboxes, stop
   and send the user to `feature-plan`.
3. **Resuming or first run?** If any task in `PLAN.md` is already `- [x]`, or `BUILD-LOG.md`
   has entries, an earlier run already cut the branch/worktree: skip to step 5. Otherwise
   continue to step 4.
4. **Cut the feature's branch/worktree.** The one point in the pipeline that touches git
   before feature code exists (see `git-workflow`'s "Branch/worktree per feature" section).
   **Already in a worktree made for this feature** (`git rev-parse --git-dir` differs from
   `--git-common-dir`, the branch isn't trunk, and the branch name with its `vN/` and type
   prefix stripped is exactly `<feature-slug>`, as `git-workflow`'s "Already in a worktree
   made for this work" says): that worktree is the feature's, so don't cut another. In a
   linked worktree whose branch names other work, stop and ask: don't commit the plan there,
   and don't cut a worktree from inside it. Run 4.1, then ask only whether to push the branch and open a draft PR (with
   any waiting review comments, as 4.3 says), commit the plan folder on the current branch as
   4.4 does, and go to step 5. Nothing touches trunk on this path. Otherwise, in order:
   1. Confirm the working tree is clean *except* for the plan folder and any new or refreshed
      mockup starters in `docs/mockups/starters/` (`feature-explore`/`feature-design`/`feature-plan` never
      commit them). Any *other* uncommitted change is unrelated work; stop and report.
   2. Confirm you're on the project's trunk branch (see `CLAUDE.md`'s Feature workflow
      section). If not, stop and ask. Don't guess which branch to fork from.
   3. **Ask the user to confirm before running any of this.** It commits to trunk, which the
      "always ask before touching main" rule covers however small the change. The same
      question asks to push the branch and open a draft PR once it's cut (step 8). First
      check the plan folder for unresolved review comments (`markdown-preview`'s "Comments before moving
      on"), and put any that are waiting on the user into this same question, so a plan with
      an open question isn't committed and built without them knowing.
   4. Commit the plan folder as-is, on trunk, with any changed project starters: `git add
      <plan-folder> docs/mockups/starters && git commit -m "docs: add plan folder for
      <feature-slug>"`.
   5. Create the branch/worktree named after `<feature-slug>`, off that commit. Prefer Claude
      Code's native worktree mechanism (`isolation: "worktree"` on the `Agent` tool, or the
      project's `WorktreeCreate` hook) so the project decides the real branch name and
      location; else fall back to `git checkout -b <feature-slug>` off trunk. Never invent a
      separate worktree/branch mechanism.
5. Before touching code, confirm `pwd` and the current branch match `<feature-slug>` (or
   whatever the project's hook named it), and that the plan-folder commit is in the new
   branch's history (`git log --oneline -5`). A `WorktreeCreate` hook that branches from
   `origin/<trunk>` instead of local trunk silently leaves out a commit that was never pushed.
   If it's missing, remove the worktree, ask the user before pushing trunk, then create it
   again.
6. **Check the demo/test site is worktree-safe, if one exists.** Check its `.csproj`
   references `Umbraco.Community.WorktreeDevPort`. Without it, the site runs on a fixed port
   (two worktrees smoke-testing at once collide, and it looks like a broken build) or on a
   random `:0` port nothing can find. If missing, **stop and flag it** and suggest re-running
   `project-init`; its "Demo site ports" step adds the package and fixes anything that finds the
   site by a hardcoded port. No demo/test site: this step is a no-op.
7. **Start the demo site once, if there is one.** From the worktree, run the start command in
   `CLAUDE.md`'s "Build & test" in the background, its output going to a log file outside the
   repo, and wait until the site answers. The port comes from `git wdp-port`. Put a
   `Demo site:` line at the top of `BUILD-LOG.md` with its URL, the start command and the log
   path. That one site serves the whole build: every `builder` and `smoke-tester` in the loop
   gets the line, and none starts another. On a resumed run, read the line back, and start the
   site the same way if it doesn't answer.
8. **Open the draft PR**, if the user said yes in step 4: push the branch and invoke
   `pr-describe --start` with the plan folder, as `git-workflow`'s "Draft PR while a build
   runs" says. Its `PR:` line goes at the top of `BUILD-LOG.md`. On a resumed run, read the
   line back; a log with no `PR:` line means the user said no, so push nothing until Finish.

## The loop

For each task still unchecked (`- [ ]`) in `PLAN.md`, in order, top to bottom. With a draft
PR open, first read its new comments, as `git-workflow`'s "Draft PR while a build runs" says:
a comment asking for a change stops the loop here, before the next task starts.

**One runner per task.** This session doesn't run a task's steps itself. It dispatches one
`general-purpose` agent (Agent tool, model sonnet) per task, told to invoke `feature-build`
with `<plan folder> --task T<n>`, and waits for it before the next task. Never two at once.
A task's builder, checks, review rounds and smoke reports then stay in the runner, and this
session keeps one short report per task, so the last task costs no more than the first.

The runner returns one of these, in under ten lines:

- **Done:** the task commit's SHA and the `--verified` line.
- **Stopped:** the task, why (a gate still failing after the rethink round, a design that's
  wrong, a check that can't run), its findings, and what's committed.
- **Question:** what it needs the user to decide, and where it left the task.

On a question, ask the user, then send the answer to the same runner with `SendMessage` to
its agent ID, so it carries on with its builder and findings intact. Start a new runner only
when that one can't be reached; the "Resuming mid-task" rule picks up its uncommitted
changes. On stopped, stop the loop and report. If the Agent tool can't start a runner here,
run the runner's steps in this session instead. A skill that follows this loop over its own file
rather than a plan folder (`change-build`, `major-upgrade`) dispatches its runners the same
way, told to invoke itself with its own argument and `--task <n>`.

**Where a runner is at.** A task can run for a long time with nothing to show in this session.
So tell each runner to keep one status line in `.umbraco-devkit/runners/<task>.md` (`T3.md`,
or `<n>.md` for a task list), in this worktree, creating `.umbraco-devkit/.gitignore` holding
`*` if it isn't there. It overwrites the file, never appends, as each step starts: the step
and what it's doing in a few words, such as `review round 2: builder fixing 3 findings` or
`smoke: running the e2e test`. The file's modified time says since when.

- **Asked where things are at**, or prompted to say what it's doing while a runner works,
  this session reads that file and the modified time, and answers from them:
  `T3: review round 2, builder fixing 3 findings (since 10:42)`, with the tasks already done.
  Never just "waiting on background work".
- **Only that file.** Never read the runner's transcript, its diff or its agents' reports to
  answer; they're what the runner exists to keep out of this session.
- **No timer.** Don't check on a runner unasked. It reports when it's done.
- **Stuck?** A line unchanged for 30 minutes is worth saying so; the user decides whether to
  stop it.
- **When it reports,** delete its file. `BUILD-LOG.md` holds the outcome.

### Running one task (`--task T<n>`)

With `--task`, you're the runner. Read `references/running-one-task.md` in full, then follow it
for that task alone. A runner working from a change file or an upgrade file reads it too. The
`<plugin>` folder in its commands is `${CLAUDE_PLUGIN_ROOT}`. Its steps, by the names other
skills use: 1 "Build", 2 "Pre-review checks", 3 "Review", 4 "Recurse", 5 "Smoke the real entry
point", 6 "Commit, tick and log, in one call", 7 "Report".

Nothing is committed before the `reviewer` returns `PASS`, whatever the size of the task. If you
can't read that file, stop and say so instead of working from memory.

## Finish

When every box is checked the build isn't done yet. Read `references/finish.md` and follow it:
the full test suite, the `Repro`, one whole-feature review over the branch, the PR through
`pr-describe`, stopping the demo site, and filing the follow-ups.

## Rules

- **An uncommitted task gets the same gate.** A spike or a script a person will run by hand
  still goes to a `builder`, then the pre-review checks, then a `reviewer`, before you hand it
  to anyone. Nothing is committed, so the task-done script can't catch a skipped review here.
  For a script that changes a real environment, ask the reviewer to check that it touches only
  the environment it's meant for, and that its cleanup removes only what it created.
- Sequential, dependency-ordered. This is a pipeline, not a parallel team.
- Builder owns code; reviewer owns the gate; this loop owns sequencing, `PLAN.md` checkbox
  state, `BUILD-LOG.md`, and `screenshots/`. Never collapse these roles. It never edits
  `README.md`: the index links `BUILD-LOG.md` from its footer, and `PLAN.md`'s checkboxes show
  progress.
- **Keep this session small.** It runs every task, so whatever it reads stays in context
  for every later turn, and a long build fills it. That's why each task goes to a runner.
  Between tasks, read the runner's report and the PR's new comments, nothing more. Inside a
  runner, read the plan folder's files, the agents' reports and short command output. Never open an image (see the top), a diff or a full build or test log
  here: the agents read those and report back. Ask each agent for a short report that points
  at files and lines instead of pasting code or output.
- The orchestrator may investigate directly: read docs, call an endpoint, read a few lines of
  a log. Anything bigger goes to a subagent that reports what it found: a `smoke-tester` for
  anything that drives the running app (a smoke, a live check, a look at a screen, a
  round trip through another product such as Deploy), a `general-purpose` one for the rest
  (many files, a whole log). A `general-purpose` agent driving a browser misses the
  smoke-tester's rules for keeping that cheap. The moment a fix touches code,
  dispatch a builder, even for one line you already know. This is easiest to break
  mid-debugging against a live system, where each small tweak feels too small to hand off.
- **Resuming mid-task.** A run can stop between a task's build and its commit. On resume, if
  the next unchecked task has uncommitted changes on the branch, don't rebuild it: send them
  to a `reviewer` as a fresh review of the whole task, then carry on from the runner's step 4.
- If a gate still fails after the rethink round, stop and report the task + findings rather
  than committing degraded code.
