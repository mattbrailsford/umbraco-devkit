---
name: issue-backlog
description: >-
  Works a tracker's open issues and community pull requests from new to closed or merged, one
  stage at a time: triage, maintainer decisions, community PRs, investigation, then fixes.
  Shows how many sit in each state and runs the next stage. Use for "work through the
  backlog", "what's next on the tracker" or "get the community PRs merged". For one known
  issue, use `issue-triage`, `investigate-bug` or `issue-resolve`; for one PR, `pr-review`.
user-invocable: true
argument-hint: "[stage to start at: triage | decisions | prs | investigate | fix, optional]"
---

# issue-backlog

The front door for getting a tracker from "a pile of issues and PRs" to "fixed and merged."
It doesn't triage, decide, review, investigate, or fix anything itself. It shows where every
open issue and community PR stands, picks the next stage, and hands that stage to the skill
that owns it.

## Scope

- IN: count issues by state and community PRs by review state, suggest the next stage, run
  it through its owning skill, run investigations in parallel and gather their results,
  apply the tracker updates the user approves, start PR reviews one at a time and fixes
  side by side, each fix in its own worktree, keep a run log the user can watch.
- OUT: triage judgments (`issue-triage`), reviewing, linking and merging a PR (`pr-review`),
  proving a cause (`investigate-bug`), the fix itself and its tracker updates
  (`issue-resolve`), and any tracker write the user hasn't approved.

## Preflight

1. Read `CLAUDE.md`'s `## Issue tracker` section. If it's missing, run `issue-triage` first;
   it owns that setup.
2. Use `issue-triage`'s State labels for the label names and what each one means.

## The board

Count open issues in each of these, and show the counts:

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

## The run log

A run scrolls out of sight in chat. Keep one file the user can keep open beside it that
answers, at a glance: what's running now, what needs them, what's next, how far the run has
come, and where every issue it touched stands.

- **Where.** `RUN.md` in the issues folder `issue-triage` keeps its drafts in (its "The
  drafts file" section), so one preview shows both the run and what's waiting for approval.
  Git ignores that folder, so the log is never committed.
- **Start.** Write it as soon as the board is counted, before asking about the first stage.
  If a `RUN.md` from earlier today exists, keep its rows and its starting counts: the run was
  cut short, by a `/clear` or a closed session, and is picking up again. Otherwise start it
  empty.
- **Keep it current.** Rewrite it after every change, not at the end of a stage: the board
  when it's counted again, a row as each issue gets a result (each investigation as it
  returns, not when the batch ends), a runner's step as it changes, and an issue's place once
  the user approves or skips its update. A PR's row changes at each step of its review, not
  only when the review ends.

### Shape

In this order. Each part is short; the top three lines are the ones read most.

1. **Title and dates.** `# Backlog run: <repo>`, then the date it started and the time of
   the last update.
2. **Three lines, always present:**
   - `Now:` what is running, each with its step and since when, from the runners' status
     files ("Where a runner is at"): `fixing #928, task 1 of 2 (since 10:02)`. "Nothing
     running" when idle.
   - `You:` how many things are under "Needs you", or "nothing".
   - `Next:` the next stage and its first two or three items in the user's order, so a fresh
     session carries on where this one stopped.
3. **Stages.** One line, every stage in "Pick the next stage" order, each marked done (✓),
   running (▶, with how far: `Fix (1 of 3)`), still to do (○, with how many), or skipped.
4. **`## Needs you`.** Every open question, every update waiting in `DRAFTS.md` (linked to
   its entry), and every label that doesn't match (below). "Nothing." when empty. It sits
   above the tables because it's the only part that waits on the user.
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
   stage that touched it. Within a group, order by issue number, except To do.
   - `### In progress`: being investigated or fixed now.
   - `### To do`: the queue, numbered in the order the user chose.
   - `### Waiting on someone else`: a reporter, an upstream fix, a release, a contributor.
   - `### Done`: closed this run, or settled with nothing more to do in it.

   Each row: issue number, linked, and title; where it is in a few plain words (`building the
   fix, task 1 of 2`, `fix merged, waiting for 18.2.1`), with a link to its PR if it has one;
   and its state label on the tracker. Keep PR links, branches and causes out of the "where"
   words beyond that; the issue holds them.
7. **`## PRs`.** One row per community PR the run touches, ordered by PR number. PR number,
   linked, and title, the issue it fixes (linked, or "none"), what was fixed here in a few
   words (or "nothing"), and one status word: `reviewing`, `waiting on you`, `sent back`,
   `merged`, `closed` or `skipped`. A PR that's approved but can't merge yet (a check failed)
   says so in place of a status.

A group or table with nothing in it says "None." rather than being left out, so the user
can tell empty from forgotten.

### Labels match the work

Each time the log is rewritten, read each touched issue's state label and open or closed
state from the tracker, and check it against where the issue is:

| Where it is | Its label should be |
|---|---|
| A fix lane started (a runner is fixing it, or a PR for it is open) | `state/in-progress` |
| Investigation proved the cause, nothing started yet | `state/ready` |
| Fix merged, not in a shipped release | no state label, as `issue-triage`'s "Already fixed?" says |
| Closed | nothing to check |

A mismatch shows `⚠` beside the label in its row, and a line under "Needs you" with the
update to fix it, drafted into `DRAFTS.md` as `issue-triage`'s Tracker comments section
says. Apply it only on the user's yes.

The usual cause is a runner's question that carried a tracker update, such as
`issue-resolve` asking to move an issue to `state/in-progress` as its lane starts. When a
runner returns a question with a tracker update in it, draft that update into `DRAFTS.md`
and list it under "Needs you" at once, before asking the user, so it can't be lost in chat.

### Security reports

A flagged issue or PR gets its number and "security report" only, never the title or
details, as `issue-triage`'s Security reports section says.

### Show it

After the first write, offer to open the issues folder with `markdown-preview`, scoped to
the folder, as its "Offering a preview" section says. Give the file's path too, for an
editor. The page refreshes on each write.

The tracker's labels stay the record. The log only shows this run's progress; losing it
loses nothing.

## Pick the next stage

The first row with anything in it, in this order, unless the argument names a stage:

1. **To triage** → invoke `issue-triage` (Skill tool) with no argument. Triage goes first
   because it's quick and it feeds every other row.
2. **Needs decision** → invoke `issue-triage` with `decisions`. It's quick, and it needs the
   user, who is here now.
3. **PRs to review or merge** → the community PR stage below. A contributor waiting on a
   reply is the costliest wait on the board, and their fix is already written.
4. **Needs investigation** → the investigation stage below. It's slower, so it comes after
   the quick stages.
5. **Ready** → the fix stage below. Fixing comes last because every stage above feeds it.
6. **Nothing left** → everything is in progress or waiting on someone else. Say so.

Say which stage is next and why in one line, and run it on the user's yes. When it finishes,
show the board again and pick again, until the user stops or nothing is left to act on.

## One runner per PR or fix

One PR review or one fix loads its own skills and a stream of subagent reports. Run in this
session, the next one would reread all of it. So this session doesn't invoke `pr-review` or
`issue-resolve` itself. For each PR or ready issue, it dispatches one `general-purpose` agent
(Agent tool), told to:

- invoke the skill (Skill tool) with the PR number or issue ID;
- keep a status line as each step starts, as "Where a runner is at" says;
- where the skill would ask the user anything (a yes to post, push or merge, a route, a
  design question), stop and return the question with what it drafted, instead of asking;
- return, in under ten lines: **done** (the outcome, and anything it posted, pushed or
  merged on a yes the user gave), **stopped** (why, and what's left), or **question**.

PR reviews run one at a time: `pr-review` checks the PR out in this working tree. Fixes run
side by side, each in a worktree of its own, as the fix stage says. On a question, ask the user, then send the answer to the same runner with `SendMessage` to
its agent ID, so it carries on with what it has loaded. A yes counts only for what the
question showed. Start a new runner only when that one can't be reached. If the Agent tool
can't start a runner here, invoke the skill in this session instead.

This session keeps only the runners' reports, the board and the run log. Keep `RUN.md`'s
`Now:` and `Next:` lines current as each runner starts and reports, so a `/clear` loses
nothing.

### Where a runner is at

A review, fix or investigation can run for a long time with nothing to show in this session.
So tell each runner, and each investigation agent, to keep one status line in
`runners/<pr-N or issue-N>.md` in the issues folder. Give the full path: an investigation
works in its own worktree. It overwrites the file, never appends, as each step of its skill
starts: the step and what it's doing in a few words, such as `building the fix: tests
running` or `waiting: question about the merge`. The file's modified time says since when.
The issues folder's preview shows these files as they change.

- **Asked where things are at**, or prompted to say what it's doing while runners work, this
  session reads those files and their modified times, and answers from them, one line per
  runner: `#391: review round 2, builder fixing 3 findings (since 10:42)`. Never just
  "waiting on background work".
- **Only those files.** Never read a runner's transcript, diff or reports to answer; they're
  what the runner exists to keep out of this session.
- **No timer.** Don't check on a runner unasked. It reports when it's done.
- **Stuck?** A line unchanged for 30 minutes is worth saying so; the user decides whether to
  stop it.
- **When it reports,** delete its file. `RUN.md` holds the outcome.
- **In the log.** Each rewrite of `RUN.md` copies each runner's line into `Now:` and the
  issue's or PR's row, with its time.

## The community PR stage

1. **Order the queue.** PRs to merge first: they need only a yes. Then PRs to review, those
   that fix an open issue first, since one merge clears both, then the one whose contributor
   has waited longest. Show the order; the user can reorder it or pick a few.
2. **Run `pr-review`** with the first PR's number, in a runner as "One runner per PR or fix"
   says. One at a time: it checks the PR out in this working tree. It reviews, links the issue the PR fixes, fixes small
   findings itself, drafts the review for the user's yes, and offers to merge. A PR goes back
   to its contributor only when its approach is wrong.
3. **Record it** in the run log's PRs table as the review goes: `reviewing` when it starts,
   the issue once it's linked, what was fixed here once `reviewer` passes it, `waiting on
   you` with the question under "Needs you", then the outcome. A merge that closes an
   issue updates that issue's row too.
4. When the runner reports done or stopped, show the board again and offer the next PR. A PR waiting on
   its contributor leaves the queue; it comes back as a PR to review once they push.

## The investigation stage

1. **Order the queue.** Sort `state/needs-investigation` issues by how bad the bug is (data
   loss or a security-adjacent fault, then a crash or a broken screen, then something
   cosmetic), then by demand (duplicates and reactions), then oldest first. Show the order;
   the user can reorder it or pick a few.
2. **Check parallel is safe.** Investigations run in parallel only when the demo site, if
   there is one, can run in several worktrees at once:
   - Its `.csproj` references `Umbraco.Community.WorktreeDevPort`, so each worktree gets its
     own port. If it doesn't, suggest `project-init`'s "Demo site ports" step.
   - Its database lives inside the worktree (such as SQLite under the site folder), not on a
     shared server. A shared database would mix one investigation's data into another's.

   If either fails, run them one at a time instead: the same dispatch, one agent at a time,
   in order.
3. **Dispatch.** Up to three at a time, unless the user asks for a different number. Each
   one is an Agent tool call with `isolation: "worktree"`, told to invoke `investigate-bug`
   (Skill tool) with the issue ID and `--unattended`, and to keep a status line as "Where a
   runner is at" says. Send a batch as parallel calls in one message.
4. **Gather.** Pull any security flag into its own list, handled as `issue-triage`'s
   Security reports section says. Draft the rest into `issue-triage`'s drafts file, as its
   "The drafts file" section says: issue, outcome (`state/ready`, `state/needs-info`,
   `state/blocked`, or a close), the cause in one line, and the drafted comment.
5. **Apply** exactly the updates the user approves, as that section says.

## The fix stage

Fixes are the slowest stage: each one builds, tests and reviews, often for hours. Run them
side by side, so one long fix doesn't hold up the rest.

1. **Order the queue.** Sort the `state/ready` issues the same way as the investigation
   queue, and show the order. The user can reorder it or pick a few.
2. **Check parallel is safe.** The same demo site checks as the investigation stage. If
   either fails, run the fixes one at a time instead, each still in its own worktree.
3. **Dispatch.** Up to three runners at once, unless the user asks for a different number,
   sent as parallel Agent calls in one message. Each one is a runner as "One runner per PR
   or fix" says, and its brief adds:
   - **Its own worktree, first.** Before invoking `issue-resolve`, pick a short kebab-case
     slug from the issue's title, and make a worktree from the main checkout on a branch
     named for it (`fix/<slug>`, or the project's `vN/` form), as `git-workflow`'s "A
     worktree on a different branch starts from the main checkout" says. Then invoke
     `issue-resolve` from that worktree, with the issue ID and the note "use `<slug>` as the
     slug". Every lane then builds there, as `git-workflow`'s "Already in a worktree made
     for this work" says, and nothing touches trunk. A `quick-fix` there commits on that
     branch, and lands through a PR like the other lanes.
   - **Never the main checkout.** Don't edit files in it or switch its branch: the other
     runners make their worktrees from it.
4. **Keep the slots full.** When a runner reports done or stopped, start the next issue in
   the queue, so the set number keep running until the queue is empty.
5. **Questions from several runners.** Ask the user one at a time, oldest first. List the
   others under "Needs you" in the run log until their turn. Send each answer to the runner
   that asked.
6. **Count what cleared.** Show the board again as each runner reports. Count an issue as
   cleared only once it closes, and name any issues it split off, so the board shows the net
   change.

## Rules

- Never write to the tracker without the user's yes, as `issue-triage`'s Rules say.
- Never fix anything itself. Ready issues go to `issue-resolve` in runners, each in its own
  worktree.
- Never review or merge a PR itself. Community PRs go to `pr-review` in a runner, one at a
  time.
- Never run the next stage without saying what it is and getting a yes. A stage can mean
  dozens of subagents.

## Hand off

Where the run log is, the board, and what's still open: issues in progress, issues waiting on
a reporter or an upstream fix, and PRs waiting on their contributor.
