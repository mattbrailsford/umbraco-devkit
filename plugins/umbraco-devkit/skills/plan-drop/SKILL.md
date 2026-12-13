---
name: plan-drop
description: >-
  Archives a plan that was dropped or replaced, with no PR left to finish: a plan folder,
  change file or upgrade file that was never built, or whose PR was closed unmerged. Asks why,
  records it, saves any lasting decision, and archives it on a short-lived branch with a PR
  (or locally when it was never committed). The source issue stays open unless you say
  otherwise. Use when you drop, abandon or replace a plan, change file or upgrade file. For
  a plan with an open PR, use `pr-ready`.
user-invocable: true
argument-hint: "[feature slug, or plan folder, change file or upgrade file path, optional]"
---

# plan-drop

Keep the plans folder to work that's still live. A plan that won't be built moves out, so an
active plan is easy to find and Claude stops reading an old design as if it were current.
This is for plans with **no PR to finish**. A plan with an open PR is archived in that PR by
`pr-ready`, which also owns the rules both skills share (see "What `pr-ready` owns").

## Where this writes

The project's archive folder, set next to the plan-folder path in `CLAUDE.md`'s "Feature
workflow" section (default `docs/archive`, one sub-folder per kind).

- **Owns:** the move, and one `> **Status:**` line at the top of the moved file (a plan
  folder's `README.md`, or the change or upgrade file under its title). That line is the only
  edit this skill makes to it.
- **Writes outside it:** the same lasting files as `pr-ready` (memory entries, nested
  `CLAUDE.md` files, link fixes, a used-up source idea file moved to the archive).
- **Never** edits any other file in a plan folder, and never an idea file.

## What `pr-ready` owns

These rules are written once, in `pr-ready`'s "Finish the PR". Follow them here as they read
there; they aren't restated:

- **Save what outlives the plan** (step 2). For a dropped plan, the one thing most worth
  saving is why it was dropped, so it isn't tried again blind.
- **Fix links into the plan** (step 3).
- **Move it** (step 4, its move bullets only): the plan folder, change file or upgrade file, and a source idea file
  once the user says nothing in it is left. An upgrade to a beta or RC that is dropped is
  archived too, since no refresh is coming.
- The status line's place and shape (step 1). The wording here differs, see "Drop it", "Write the status line".

## Preflight

1. **Resolve what is dropped.** Use the argument; else list the plan folders, change files and
   upgrade files and ask which. Don't guess from age or contents.
2. **Find where it stands.**
   ```bash
   gh pr list --head <branch> --state all --json number,state,isDraft,mergedAt,url,headRefName
   ```
   - **An open PR:** not this skill. Point at `pr-ready`. If the user wants the work thrown
     away, they close the PR themselves, then run this skill.
   - **Merged:** the work shipped, so there is nothing to drop. Say so and stop.
   - **Closed without merging, or no PR at all:** this skill. Carry on.
3. **Where does it live?** `git ls-files <path>`.
   - **On trunk** (a plan folder usually is): archive on a branch with a PR.
   - **Only on a closed branch** (a change file or upgrade file is committed on its own
     branch, never trunk): note the file's branch. Step 2's PR gives it (its `headRefName`); with no PR, find it
     with `git log --all --oneline -- <file>` and `git branch -a --contains <sha>`. If the
     branch was deleted and no commit holds the file, stop and tell the user. Touch nothing
     yet: "Drop it" step 1 brings it over.
   - **Never committed anywhere** (untracked): archive locally, with no branch, no commit
     and no PR.
4. **Check the working tree is clean** (apart from an untracked plan) and you're on the
   version line's trunk, level with its remote. If not, stop and report.
5. **Check for unresolved review comments** in the plan, following `markdown-preview`'s
   "Comments before moving on". List any still open and ask before archiving.
6. **Find the source.** A plan folder's `BRIEF.md` `Source pitch:` or `Source idea:` line; a
   change or upgrade file's `Source:` line. An issue stays as it is (see Ask once); an idea
   file may be archived (step 3 of "What `pr-ready` owns").

## Ask once

Before changing anything, ask for one yes. "Drop the plan" starts this skill; it isn't the
yes. Only an answer to this question, or an earlier message that already approves what it
covers, is. One question covers:

- **Why** it ends: dropped (and why, in one line) or replaced (and by which plan, or
  by nothing yet written, and what carried over). Ask it only if the user hasn't already said.
- what it will do: the branch name, the one commit, the push and the PR (or the local move
  alone, for an uncommitted plan);
- what it will save to memory or a `CLAUDE.md`, and any links it will repoint;
- a source idea file: whether anything in it is still left;
- the source issue: it stays open, since a dropped plan hasn't done what the issue asked.
  The user can say now to close it. If they do, it's closed as not planned, with a one-line
  comment of the reason, at the Hand off.

## Drop it

1. **Cut the drop branch first** (committed plan or file; not for an untracked one). Branch
   off trunk, named per `git-workflow` (for example `docs/drop-<slug>`). For a file only on a
   closed branch, then `git checkout <branch> -- <file>` (its screenshots folder too). A branch that exists only on the remote needs `origin/<branch>` there. Nothing else is touched, and the PR adds
   the file to trunk already archived.
2. **Write the status line**, in the place `pr-ready` step 1 gives:

   ```md
   > **Status:** Dropped <DD-MM-YYYY>. <one line: why>
   > **Status:** Replaced by `<other-slug>` <DD-MM-YYYY>. <one line: what carried over>
   ```

   `Replaced by <name>` names a plan, change file or upgrade file by name, never a path.
3. **Save, fix links, move** (`pr-ready` steps 2 to 4; from step 4 only its move bullets,
   not its "one commit on the PR's branch" line, which is step 4 here). Why it was dropped is
   always saved, unless a lasting file already says it. Other decisions save only what future
   work needs; if there are none, say so rather than inventing an entry.
4. **Commit and open the PR.** Committed plan or file: one commit on the step 1 branch,
   `docs: archive <slug> plan`. The question's yes also covers the push; then invoke
   `pr-describe` (Skill tool) to open the PR. Never commit the move to trunk. Untracked
   plan: stop after step 3. Nothing to commit.

## Rules

- Never commit the move to trunk, and never merge the PR.
- Never comment on or close the source issue without the user's say-so in the one question.
- Never edit a plan's files beyond its status line.
- A plan with an open PR is `pr-ready`'s, not this skill's.

## Hand off

Report what was archived and where, why it ended, what was saved, the links repointed, any
idea file archived, the PR link (or "archived locally, nothing to commit"), and what
happened to the source issue (left open, or closed as not planned). Then any loose ends, one
line each.

- **If another skill started this one**, return the loose ends and the issue comment and close
  as drafts, and stop. That skill decides what runs next.
- **Otherwise**, post the issue comment and close only if the user said yes to it
  (`gh issue comment`, then `gh issue close --reason "not planned"`). Then invoke `work-items`
  (Skill tool) and follow "Filing follow-ups" for the loose ends; with no setting, list them
  in the reply, one line each. Tell the user the PR is theirs to merge.
