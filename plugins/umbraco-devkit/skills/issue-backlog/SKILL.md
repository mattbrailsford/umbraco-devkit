---
name: issue-backlog
description: >-
  Clears a tracker's open issues and community pull requests in one run that stops for the
  user only twice: once to approve each issue's fix approach, once to review the finished
  PRs. Triages and investigates in one pass, builds every approved fix on every supported
  version line unattended, then merges what the user approves. Use for "process the
  backlog", "work through the backlog", "what's next on the tracker" or "get the community
  PRs merged", and when picking a run back up, such as answering its approvals or PR
  review ("yes to #80, no to #84"). For one known issue, use `issue-triage`, `investigate-bug` or
  `issue-resolve`; for one PR, `pr-review`.
user-invocable: true
argument-hint: "[part to run: triage | decisions | investigate | prs | fix | review, optional]"
---

# issue-backlog

> **After a compaction, run this skill again before going on.** Claude Code may keep only the
> start of a long skill, so later steps can be missing without any sign.

The front door for getting a tracker from "a pile of issues and PRs" to "fixed and merged,"
ideally within a day. It doesn't triage, decide, review, investigate, or fix anything
itself. It runs the skills that do, side by side, and gathers everything that needs the user
into two stops:

1. **Stop 1, the approaches.** Every issue the run can act on, with its cause, the best fix,
   the release that fix fits, and the one comment to post. The user says yes, change, or skip
   per row.
2. **Stop 2, the PRs.** Every finished fix, with its PR on every supported line, and every
   reviewed community PR. Yes merges it; no sends it back with the reason.

Between the stops the run never asks. Asking the user is what made runs slow: a yes for each
PR, each port, and each comment.

## Scope

- IN: count the board, triage and investigate in one pass, show stop 1, build approved fixes
  and their ports in runners, review community PRs in runners, show stop 2, merge what's
  approved in order, send back what isn't, keep a run log the user can watch, and apply the
  label changes the run's work makes.
- OUT: triage judgments (`issue-triage`), proving a cause (`investigate-bug`), the fix and
  its ports (`issue-resolve` and the lanes it starts), reviewing a community PR
  (`pr-review`), the release itself, and any comment, close or new issue the user hasn't
  approved at a stop.

## Preflight

1. Read `CLAUDE.md`'s `## Issue tracker` section. If it's missing, run `issue-triage` first;
   it owns that setup.
2. Use `issue-labels`' State labels for the label names and what each one means.
3. Read the supported version lines from `CLAUDE.md`, with each line's phase, as
   `change-backport`'s Preflight does. Every active line gets every fix; a line taking
   security fixes only gets none from a backlog run.

## The board

Count open issues in each of these, and show the counts. `issue-labels`' script counts the
issue rows (`board --json`); add the re-triage cases below to To triage.

| Row | What it holds |
|---|---|
| To triage | No state label, plus anything `issue-triage`'s no-argument run would pick up again (a reporter reply, a needs-info timeout, a closed blocker) |
| Needs decision | `state/needs-decision` |
| Needs investigation | `state/needs-investigation` |
| Waiting | `state/needs-info` and `state/blocked` not yet due for another look |
| Ready | `state/ready` |
| In progress | `state/in-progress` |
| PRs to review | Community PRs with no maintainer review since their newest commit |
| PRs to merge | Community PRs a maintainer approved, with no commit since |
| PRs waiting | Drafts, and community PRs a maintainer asked to change, with no commit since |

A community PR is an open PR whose author is outside the team and isn't a bot. On GitHub,
`gh pr list` doesn't give the author's role, so read it from
`gh api repos/<owner>/<repo>/pulls --paginate`, and who the team is from the repo's owner
(`gh api repos/<owner>/<repo> --jq .owner.type`):

- **Owned by an organization:** the team is `OWNER` and `MEMBER`. A `COLLABORATOR` is
  someone outside the organization given access to the repo, such as a partner or
  contractor, so their PRs still count as community PRs.
- **Owned by a user:** the team is `OWNER` and `COLLABORATOR`, since a personal repo has no
  members and its collaborators are the maintainers.

`user.type` `Bot` never counts. Bot PRs, such as Dependabot's, belong to
`dependency-review`. A maintainer's review is a review by anyone on the team; compare the
newest one's time with the PR's newest commit.

## What a run takes on

A run exists to clear the tracker and ship one patch release. What it takes on follows from
that:

- **Bugs whose best fix fits a patch release** are built in this run, on every active line.
- **Small new issues join.** An issue opened during the run, or a follow-up a fix finds, goes
  through the same pass and into the build when its best fix fits a patch. Leaving small
  requests for the next run defeats the point of clearing. Its approach is shown at stop 2,
  beside its PR, instead of waiting for a stop 1 that has passed.
- **Held back:** an issue whose best fix needs a minor or major release, or a design. That
  includes most enhancements. It goes to stop 1 with where it should go instead, and leaves
  the run unless the user picks a quick patch (below).
- **Security reports leave at once,** as `issue-triage`'s Security reports section says.
  Nothing about them is labelled, posted, or written to the run's files.
- **Waiting on someone else** (a reporter, an upstream fix, a contributor) is skipped.

### The best fix decides

Every approach the run shows is the best fix for the system: the one that removes the cause
where it lives, as `investigate-bug`'s report gives it, never just the fastest way to close
the issue. Which release that fix fits, by semver, decides where the issue goes: a patch
release keeps it in this run, anything bigger holds it back.

A quick patch is shown only beside a held-back best fix, never on its own, and the run never
picks it. If the user picks it at stop 1, it's built in this run as a stopgap, the way
`quick-fix`'s step 3 says, with its marker and a drafted issue for the best fix. That issue
is filed at stop 2, with the stopgap's PR.

## Tracker writes in a run

Saying "process the backlog" is the user's yes to the label changes the run's own work
makes. Labels can be undone and promise nothing, so they apply as the work reaches them,
without a question:

- the type label and first state as an issue's assessment finishes;
- `state/in-progress`, with the user assigned, as its fix runner starts;
- back to `state/ready`, unassigned, when its work is parked or held back;
- the merge-time change, through `issue-labels`' script (`fix`), after stop 2 merges it.

Everything a reader is told waits for a stop: every comment, every close, and every new
issue. Comments go public at once and email everyone watching, so the user reads each one,
but only as part of a row they're already approving. One yes on a row covers the work and
its comment; there is never a separate question about posting.

Each issue gets at most two comments from a run: one at stop 1 (what was found and what
happens next), and one at stop 2 ("Fix landed"). Both follow `issue-triage`'s Tracker
comments section, which already rules out promising a date or a release. Name no version
number until the release has shipped; say "expected in an upcoming release" instead.

## The run

Start it as soon as the board is counted, with one line saying what it will do (how many
issues to assess, PRs to review, ready issues to show at stop 1) and no question. The
argument narrows it to one part:

| Argument | Runs |
|---|---|
| none | the whole run, in the order below |
| `triage`, `investigate` | Assess, then stop 1, for issues to triage or investigate only |
| `decisions` | Stop 1 for `state/needs-decision` issues only |
| `fix` | Stop 1 for `state/ready` issues only, then Build |
| `prs` | Community PR reviews, then stop 2 for those only |
| `review` | Stop 2 for what's already built, then Merge |

1. **Assess.** Triage and investigation in one pass (below). Community PR reviews start
   now too, sharing the same slots: they need nothing from stop 1.
2. **Stop 1.** Every issue that came out of Assess, every `state/needs-decision` issue, and
   every `state/ready` issue not yet built.
3. **Build.** The approved fixes and their ports, in runners, side by side, with any
   community PR reviews still running.
4. **Stop 2.** Every runner's result.
5. **Merge** the approved rows in order. Sent-back rows return to Build, and only they come
   back at the next stop 2.

The run ends when Build's queue is empty and stop 2 has nothing left on it.

**Picking a run back up**, such as the user answering a stop in a fresh session, starts by
reading `RUN.md` and the drafts file. The answers refer to their rows: act on the PRs,
lines and drafts written there, by number, never on placeholders.

## Assess: triage and investigation in one pass

In a backlog run, the point is to clear, so an issue that needs investigating gets
investigated straight away. The reporter gets one comment saying what was found, not one for
triage and another a day later.

1. **Triage.** Invoke `issue-triage` (Skill tool) with no argument (or with `decisions` for
   needs-decision issues). It returns drafts, never posting. Pull out security flags first.
   The parallel checks in Build's step 1 apply to every agent the run starts, from here on.
2. **Investigate** each issue the triage puts at `state/needs-investigation`, and each one
   already labelled that way, without waiting for the rest of triage. Each is one Agent tool
   call with `isolation: "worktree"`, told to invoke `investigate-bug` (Skill tool) with the
   issue ID and `--unattended`, and to keep a status line as "Where a runner is at" says. Up
   to three at a time, together with community PR runners, unless the user asks for a
   different number. Its report gives the cause, the best fix, the release it fits,
   and a quick patch when the best fix doesn't fit a patch.
3. **Ready issues from earlier runs** need no investigation; their approach comes from their
   latest `Notes for the fix`. If those have no best fix or release, run the investigation
   above for that issue.
4. **Merge the drafts.** For an investigated issue, the comment is investigation's outcome,
   with triage's findings folded into its notes, as `issue-triage`'s Tracker comments section
   says for one pass. Apply each issue's labels now, as "Tracker writes in a run" says.

## Stop 1: the approaches

Write the rows into `issue-triage`'s drafts file, one section per issue, as its "The drafts
file" section says, and offer the preview with approval on. Each row:

- what the issue is, in a line;
- the cause, or the decision needed;
- the best fix, and the release it fits (`patch`, `minor`, `major`, or `needs a design`);
- for a held-back fix: the quick patch and what it leaves broken, or "none";
- the dependency, when one fix needs another (see "When one fix needs another");
- the recommendation in one line: build now, hold back (and for where: the next minor,
  the next major, `feature-explore`), or the quick patch now;
- the one comment, written out.

Put the rows that will be built first, then held back, then closes and needs-info. The user
answers per row, in the preview or in chat: **yes** (as recommended), **change** (a
different approach, or the quick patch), or **skip** (no comment; the issue keeps its label
and waits for the next run). A yes in chat that names some rows covers only those.

On the answers:

- Post each approved comment and apply its close, if it has one.
- **Built in this run:** add to Build's queue, in the order shown.
- **Held back:** `state/ready`, unassigned. Its row moves to the run log's Held back group,
  with where it goes.
- A yes also approves pushing each fix's branches and opening their draft PRs, so Build
  never asks. Never for a security fix, as `git-workflow`'s "Draft PR while a build runs"
  says.

## Build

Fixes are the slowest part of a run: each builds, tests and reviews, often for hours. Run
them side by side so one long fix doesn't hold up the rest, and let nothing stop to ask.

1. **Check parallel is safe.** Runners work side by side only when the demo site, if there
   is one, can run in several worktrees at once:
   - Its `.csproj` references `Umbraco.Community.WorktreeDevPort`, so each worktree gets its
     own port. If it doesn't, suggest `project-init`'s "Demo site ports" step.
   - Its database lives inside the worktree (such as SQLite under the site folder), not on a
     shared server. A shared database would mix one fix's data into another's.

   If either fails, run them one at a time instead: the same dispatch, one at a time, in
   order.
2. **Dispatch.** Up to three runners at once, unless the user asks for a different number,
   sent as parallel Agent calls in one message: fixes from Build's queue, and any community
   PRs still waiting (below). Each is a runner as "One runner per fix or PR" says.
3. **Keep the slots full.** When a runner reports, start the next item in the queue, until
   the queue is empty.
4. **New small issues** a runner drafts, or that open on the tracker during the run, go
   through Assess and join the queue when their best fix fits a patch, as "What a run takes
   on" says.
5. Show the board again as each runner reports.

### A fix runner's brief

Before invoking `issue-resolve`, the runner picks a short kebab-case slug from the issue's
title, and makes a worktree from the main checkout on a branch named for it (`fix/<slug>`, or
the project's `vN/` form), as `git-workflow`'s "A worktree on a different branch starts from
the main checkout" says. A fix that needs another starts from that fix's branch instead (see
below). It never edits files in, or switches the branch of, the main checkout: the other
runners make their worktrees from it.

Then it invokes `issue-resolve` from that worktree with the issue ID and notes that answer
its questions in advance, as its Preflight step 7 says:

- the approach approved at stop 1, and the route it fits;
- "use `<slug>` as the slug";
- "push the branch and open draft PRs: yes";
- "port to these lines: <every other active line>", each port starting from this fix's
  branch, unmerged, as `change-backport` allows when the source and its ports are reviewed
  together;
- "tracker updates: draft only";
- "follow-ups: fold in what shares the cause; draft the rest as issues".

It returns, in under fifteen lines: each line's PR, each port marked **clean** (applied with
no change to the code beyond the conflicted lines) or **adapted** (and how), the review
verdicts, what was verified end to end, the choices it made (below), the drafted "Fix landed"
comment, and any drafted follow-up issues.

## One runner per fix or PR

One fix or one PR review loads its own skills and a stream of subagent reports. Run in this
session, the next one would reread all of it. So this session doesn't invoke
`issue-resolve` or `pr-review` itself. For each fix or community PR, it dispatches one
`general-purpose` agent (Agent tool), told to:

- invoke the skill (Skill tool) with the issue ID or PR number, and the notes its brief
  gives;
- keep a status line as each step starts, as "Where a runner is at" says;
- **never ask.** Where the skill would ask the user anything its notes don't answer, take
  the option the skill recommends when it stays within the approved approach and can be
  undone before merge, and record it as a choice: what was asked, what it chose, and why.
  When it can't choose safely (the approach turned out wrong, the fix outgrew a patch, a
  security finding), stop with the work committed on its branch and return **parked**, with
  why. A security finding stops as `issue-triage`'s Security reports section says, and
  pushes nothing more;
- return **done** (with its brief's report) or **parked**.

This session keeps only the runners' reports, the board and the run log. Keep `RUN.md`'s
`Now:` and `Next:` lines current as each runner starts and reports, so a `/clear` loses
nothing. If the Agent tool can't start a runner here, invoke the skill in this session
instead, with the same notes.

A parked issue goes back to `state/ready`, unassigned, and shows at stop 2 with why, so the
user can approve a new approach for the next pass or hold it back.

### Where a runner is at

A review, fix or investigation can run for a long time with nothing to show in this session.
So tell each runner, and each investigation agent, to keep one status line in
`runners/<pr-N or issue-N>.md` in the issues folder. Give the full path: they work in their
own worktrees. It overwrites the file, never appends, as each step of its skill starts: the
step and what it's doing in a few words, such as `building the fix: tests running` or
`porting to v17: reviewer`. The file's modified time says since when. The issues folder's
preview shows these files as they change.

- **Asked where things are at**, or prompted to say what it's doing while runners work, this
  session reads those files and their modified times, and answers from them, one line per
  runner: `#391: port to v17, reviewer round 2 (since 10:42)`. Never just "waiting on
  background work".
- **Only those files.** Never read a runner's transcript, diff or reports to answer; they're
  what the runner exists to keep out of this session.
- **No timer.** Don't check on a runner unasked. It reports when it's done.
- **Stuck?** A line unchanged for 30 minutes is worth saying so; the user decides whether to
  stop it.
- **When it reports,** delete its file. `RUN.md` holds the outcome.
- **In the log.** Each rewrite of `RUN.md` copies each runner's line into `Now:` and the
  issue's or PR's row, with its time.

## Community PRs

A contributor waiting on a reply is the costliest wait on the board, and their fix is
already written, so their reviews start with Assess, before anything else needs a slot.

1. **Order the queue.** PRs to merge first: they need only a yes. Then PRs to review, those
   that fix an open issue first, since one merge clears both, then the one whose contributor
   has waited longest.
2. **Run `pr-review`** in a runner, as "One runner per fix or PR" says, dispatched with
   `isolation: "worktree"` so its checkout doesn't touch the main checkout or another
   runner's. Its notes: "nothing posted, pushed or merged: return the drafted review, the
   fixes committed here, and the merge recommendation". It reviews, links the issue the PR
   fixes, fixes small findings itself, and returns those for stop 2. A PR goes back to its
   contributor only when its approach is wrong.
3. On a yes at stop 2, send it to the same runner with `SendMessage` to its agent ID, so it
   posts, pushes and merges with what it has loaded. If that runner can't be reached, start
   a new one on the same PR with the approved drafts.

## When one fix needs another

Two fixes depend on each other when one can't work, or can't be reviewed, without the
other's change: B calls something A adds, or B's fix is on top of code A rewrites. Two
fixes that only touch the same file don't: that's a merge order, handled by Merge.

- **Spot it** at stop 1, from the two approaches, or when a runner says its fix needs
  another's change. Show it on both rows: "B needs A".
- **Build B on A.** B's runner starts once A's has committed, from A's branch, and each of
  B's ports from A's port on that line. Its PRs are stacked, as `git-workflow`'s "stacked
  PR" says.
- **Show them as a pair** at stop 2, A first.
- **A no on A sends B back too.** B is rebuilt on A's new version.
- **B merges only after A.** A yes on B without one on A holds B until A is approved.

## Stop 2: the PRs

Write the rows into the drafts file, one section per fix (headed by its issue, so
`DRAFTS.md#<number>` still links) and one per community PR, and offer the preview with
approval on. Each fix row:

- the issue, and the approach that was approved;
- one PR per line, each port marked clean or adapted, with how it was adapted;
- what was verified end to end, and the review verdicts;
- the choices the runner made, each in a line;
- for an issue that joined during Build: its approach, since it skipped stop 1;
- any drafted follow-up issue;
- the "Fix landed" comment, written out.

A community PR row: the drafted review, what was fixed here, and the merge recommendation.
Parked issues get a row too, with why, and an approach to approve for the next pass or hold
back.

The user answers per row:

- **Yes** merges every PR of the row and posts its comment and drafted issues, as Merge says.
  An adapted port is part of the row and is covered by the yes; the row shows how it was
  adapted, so the user sees it before saying yes.
- **No, with a reason** sends the row back to Build. Its runner gets the reason as a note,
  on the same branches; `SendMessage` to the same runner if it can be reached, else a new
  one. Only that row comes back at the next stop 2.

## Merge

Merge the approved rows one at a time, in queue order, a needed fix before the one that
needs it. For each PR in a row:

1. Update its branch from its base if the base moved, and wait for its checks.
2. **A clash** (the update conflicts, or a check fails after it): send it to the row's
   runner to resolve, rerun the tests and the reviewer. If that passes and changed nothing
   beyond the conflicted lines, merge it. If it changed more, or still fails, the row goes
   back to Build and returns at the next stop 2: the yes covered the diff that was shown.
3. `gh pr ready`, then merge with the project's merge method. A merge to a line's
   integration branch is what `git-workflow`'s "always ask" rule covers; the row's yes at
   stop 2 is that ask.

Once every PR of a row has merged, post its "Fix landed" comment and file its drafted
issues, then run `issue-labels`' script with `fix` on the issue, as its Label lifecycle says.
A row that merged on some lines but not others keeps `state/in-progress` until the last one
merges.

## The run log

A run scrolls out of sight in chat. Keep one file the user can keep open beside it that
answers, at a glance: what's running now, what needs them, what's next, how far the run has
come, and where every issue it touched stands.

- **Where.** `RUN.md` in the issues folder `issue-triage` keeps its drafts in (its "The
  drafts file" section), so one preview shows both the run and what's waiting for approval.
  Git ignores that folder, so the log is never committed.
- **Start.** Write it as soon as the board is counted. If a `RUN.md` from earlier today
  exists, keep its rows and its starting counts: the run was cut short, by a `/clear` or a
  closed session, and is picking up again. Otherwise start it empty.
- **Keep it current.** Rewrite it after every change, not at the end of a part: the board
  when it's counted again, a row as each issue gets a result (each investigation as it
  returns, not when the batch ends), a runner's step as it changes, and an issue's place
  once the user answers its row.

### Shape

In this order. Each part is short; the top three lines are the ones read most.

1. **Title and dates.** `# Backlog run: <repo>`, then the date it started and the time of
   the last update.
2. **Three lines, always present:**
   - `Now:` what is running, each with its step and since when, from the runners' status
     files ("Where a runner is at"): `fixing #928, port to v17 (since 10:02)`. "Nothing
     running" when idle.
   - `You:` which stop is waiting and how many rows it has, or "nothing until stop 2".
   - `Next:` the next part and its first two or three items in queue order, so a fresh
     session carries on where this one stopped.
3. **Parts.** One line: Assess, Stop 1, Build, Stop 2, Merge, each marked done (✓), running
   (▶, with how far: `Build (2 of 5)`), still to do (○), or skipped.
4. **`## Needs you`.** The stop that's waiting, linked to the drafts file, and any label
   that doesn't match (below). "Nothing." when empty. It sits above the tables because it's
   the only part that waits on the user.
5. **`## Progress`.** The board as a table with two count columns, `At start` and `Now`,
   plus one row for issues closed and PRs merged this run. Link each row's name to the
   tracker's own list, when the tracker has a filtered list a link can open. On GitHub
   that's an issue search for open issues with the row's labels, such as
   `https://github.com/<owner>/<repo>/issues?q=is:issue+is:open+label:state/ready`: several
   labels in one row join with commas (`label:state/needs-info,state/blocked`), and To
   triage excludes every state label (`-label:state/ready` for each). A PR row links to the
   open PR list (`https://github.com/<owner>/<repo>/pulls`). The tracker link shows every
   issue with the label, so it can differ from a count that leaves some out.
6. **`## Issues`.** Every issue the run touched, grouped by where it is now, not by the
   part that touched it. Within a group, order by issue number, except To do.
   - `### In progress`: being assessed, built or merged now.
   - `### To do`: the queue, numbered in order.
   - `### Held back`: its best fix needs a minor, a major or a design, with where it goes.
   - `### Waiting on someone else`: a reporter, an upstream fix, a release, a contributor.
   - `### Done`: closed this run, or settled with nothing more to do in it.

   Each row: issue number, linked, and title; where it is in a few plain words (`building
   the fix, port to v17`, `parked: fix outgrew a patch`, `merged on all lines`), with a link
   to its PR if it has one; and its state label on the tracker. Keep PR links, branches and
   causes out of the "where" words beyond that; the issue holds them.
7. **`## PRs`.** One row per community PR the run touches, ordered by PR number. PR number,
   linked, and title, the issue it fixes (linked, or "none"), what was fixed here in a few
   words (or "nothing"), and one status word: `reviewing`, `at stop 2`, `sent back`,
   `merged`, `closed` or `skipped`. A PR that's approved but can't merge yet (a check
   failed) says so in place of a status.

A group or table with nothing in it says "None." rather than being left out, so the user
can tell empty from forgotten.

### Labels match the work

Each time the log is rewritten, run `issue-labels`' script with `check --json` on every
touched issue. It answers for every issue with a linked PR. For the rest, check the label
against the run itself:

- A runner is fixing it → `state/in-progress`.
- Held back, parked, or investigation proved the cause and nothing has started →
  `state/ready`.

A label mismatch is fixed at once, as "Tracker writes in a run" allows, and noted in the
issue's row. A mismatch whose fix is a close (its fix merged before this run) waits for the
user like any close: show `⚠` beside the label and a line under "Needs you", with the
change drafted into the drafts file. A fix that fails gets the same `⚠` and line.

### Security reports

A flagged issue or PR gets its number and "security report" only, in chat, never the title
or details, as `issue-triage`'s Security reports section says. It never appears in `RUN.md`
or the drafts file.

### Show it

After the first write, offer to open the issues folder with `markdown-preview`, scoped to
the folder, as its "Offering a preview" section says. Give the file's path too, for an
editor. The page refreshes on each write.

The tracker's labels stay the record. The log only shows this run's progress; losing it
loses nothing.

## Rules

- Ask the user only at the two stops. Everything between them runs without a question.
- Never post a comment, close an issue, or file an issue except on a row the user approved
  at a stop. Labels follow "Tracker writes in a run".
- Never merge, push to a contributor's branch, or post a review except on a stop 2 yes, and
  never more than the row showed.
- Never fix anything itself. Fixes go to `issue-resolve` in runners, each in its own
  worktree; community PRs to `pr-review` in runners.
- Never propose a quick patch as the plan. The best fix leads; a quick patch only sits
  beside a held-back one.

## Hand off

Where the run log is, the board at start and now, what merged on which lines, what's held
back and where it goes, what's parked, and what's waiting on someone else. Releasing what
merged belongs to the project's own release process.
