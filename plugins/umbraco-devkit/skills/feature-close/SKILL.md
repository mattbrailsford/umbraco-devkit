---
name: feature-close
description: >-
  Closes a feature's plan folder once the work is over: records how it ended, moves lasting
  decisions into project memory, and archives the folder. Use once a feature is built and
  tested, to archive its plan inside the open PR before it merges; after a merge, if that was
  missed; or when a plan is dropped or replaced.
user-invocable: true
argument-hint: "[feature slug or plan folder path, one or more, optional]"
---

# feature-close

Keep the plans folder to work that's still live. A closed plan moves out, so an active plan is
easy to find, and Claude stops reading an old design as if it were the current one. What the
plan decided that still matters moves somewhere that lasts first, so nothing points into the
archive.

The best time is **when the user has tested the feature and its PR is still open**. The move
is then the PR's last commit: no second PR to review, and trunk only gets the move if the
feature merges.

## Where this writes

The project's archive folder, set next to the plan-folder path in `CLAUDE.md`'s "Feature
workflow" section (default `docs/archive/`, one sub-folder per kind of plan). A feature's
plan folder moves from `docs/plans/<feature-slug>/` to `docs/archive/plans/<feature-slug>/`.

- **Owns:** the move, and one `> **Status:**` line at the top of the plan folder's
  `README.md`. That line is the only edit this skill makes inside the plan folder.
- **Writes outside it:** `.claude/memory/` entries and nested `CLAUDE.md` files for what the
  plan decided, link fixes in lasting files (step 3), moving a used-up source idea file to
  `docs/archive/ideas/` (step 5), and, when `work-items` says to close it, a comment and a
  close on a source issue (drafted in step 5, posted at Hand off, and only once the PR has
  merged). It never edits an idea file.
- **On GitHub:** the PR's "Before merge" line (step 7), and nothing else in its description.
- **Never** edits any other file in the plan folder. They record what happened at the time;
  rewriting them after the fact loses that.

`major-upgrade` archives its own upgrade checklist, and `change-build` its change file, with
the same steps (see each one's "Archive" section).

## Scope

- IN: one or more closed plan folders on one version line.
- OUT: plans with work left to build. Reference docs, memory, and logs:
  those describe how things are now, so they get updated, never archived.

## Preflight

1. **Resolve the plan folders.** Use the argument, looking in the plans path and then in
   `<archive-path>/plans/` (an already-archived plan, see step 2); else list the folders
   under the plans path and ask which are closed. Don't guess from age or file contents.
2. **Find where each plan stands.** Look for its PR by the feature's branch name:
   ```bash
   gh pr list --head <branch> --state all --json number,state,isDraft,baseRefName,mergedAt,url
   ```
   - **Open, draft or not:** archive on the PR's own branch. If `PLAN.md` has an unticked
     task (`- [ ]`), stop: the feature isn't built yet. Name the tasks left and send the user
     to `feature-build`.
   - **Merged into this line's trunk:** shipped. Note the PR and the merge date. Archive on a
     new branch off trunk.
   - **Merged, and the plan is already archived** (`<archive-path>/plans/<feature-slug>/`
     exists, the live folder doesn't): nothing to move. Only a source issue that `work-items`
     closes is left: do step 5's issue part, read `BRIEF.md` from the archive, ask the one
     question (the source issue's close, and whether an idea issue has anything left) before
     posting, post at Hand off, and stop. No move, no commit. A message that already approves
     the close counts as that yes: don't ask again.
   - **Closed without merging, or no PR at all:** ask whether it was abandoned (and why, in
     one line) or superseded (and by which plan). Archive on a new branch off trunk.

   A feature that ships to more than one version line (`v17/dev` and `v18/dev`) is archived
   on each line by its own run, in that line's PR or after it merges. Each line's archive is
   its own.

3. **Check the working tree is clean** and you're on the right branch: the PR's branch, level
   with its remote, for an open PR (work in its worktree if it has one); the version line's
   trunk (see `CLAUDE.md`'s "Feature workflow" section) otherwise. If the tree isn't clean or
   the branch has diverged, stop and report.

4. **Check for unresolved review comments** in each plan folder, following
   `markdown-preview`'s "Comments before moving on". Archiving takes the plan out of the
   working set, so list any still open and ask before closing it.

## Close each plan

**Stop and ask first.** Before writing or moving any file, show the user what each step will
change, ask for a yes, and end your reply there. "Close out the plan" starts this skill; it
isn't the yes, however finished the feature sounds. Only an answer to this question, or a
message that already approves the archive itself ("you've got my yes for the archive"), is.
Put every ask in that one question: the idea-left question and the source-issue close
(step 5). Don't add a stop for either. For an open PR, the question also:

- says the PR is still open, gives its number, and says the plan is archived on its branch;
- says a source issue that `work-items` closes stays open for now: it closes after the PR
  merges (see step 5), so there's no close to approve yet;
- asks whether they've finished testing, since feedback is easier to handle while the plan is
  live;
- covers the push, and, for a draft, offers to mark the PR ready for review afterwards. They
  can say no to that part and click the button on GitHub themselves.

1. **Write the status line.** Add it at the top of the plan folder's `README.md`, under the
   title:

   ```md
   > **Status:** Shipped in #<PR> into `<trunk>`. <one line: anything left undone>
   > **Status:** Abandoned <date>. <one line: why>
   > **Status:** Superseded <date> by `<other-slug>`. <one line: what carried over>
   ```

   The "Shipped" line has no date: an open PR hasn't merged yet, and the PR has the date.

   No `README.md`? Create one with the title, the status line, and a plain list of the files
   in the folder. Never copy the status line into the other files.

   "Anything left undone", and any other loose end found while closing, is also a follow-up
   to file (see Hand off).

2. **Save what outlives the feature.** Read `DECISION-LOG.md`, `ARCHITECTURE.md`, and
   `SPEC.md`. For each decision or explanation that future work needs, pick its lasting home
   (as `feature-explore` and `feature-design` do when they record a decision):
   - A rule for one directory or module: that directory's `CLAUDE.md`.
   - A project-wide decision: `.claude/memory/`, type `decision`. See
     `.claude/memory/README.md` for the format.
   - A longer "how this works": the project's own reference docs, if it keeps any. If it
     doesn't, keep only the rule and its reason, in one of the two homes above.

   Skip what a lasting file already says. Most of a plan is about how the work got done, and
   that stays in the archive. An abandoned plan usually has one thing worth saving: why it
   was dropped, so it isn't tried again blind.

3. **Fix links into the plan.** Search the repo, outside the plans and archive folders, for
   links into this plan folder:
   ```bash
   git grep -n "<plans-path>/<feature-slug>" -- ':!<plans-path>' ':!<archive-path>'
   ```
   Each hit breaks a rule in `CLAUDE.md`'s "Plans and the archive" section:
   - **In code:** replace the link with the reason itself, in a line or two. A longer reason
     belongs in the nested `CLAUDE.md` from step 2.
   - **In a `CLAUDE.md`, memory, or reference docs:** point it at the home from step 2.

   If nothing in step 2 fits, step 2 missed something: go back. Plans and ideas refer to
   each other by name, so they need no fixing. An old path link in another plan is history:
   leave it.

4. **Move the folder.** `git mv <plans-path>/<feature-slug> <archive-path>/plans/<feature-slug>`.
   Links inside the folder are relative, so they still work.

5. **Check the source.** `BRIEF.md` may have a `Source pitch:` or `Source idea:` line.
   - **An idea file name** (see `CLAUDE.md`'s "Ideas"): ask the user whether anything in it is
     still left to do. Other live plans may be building other parts of it. If nothing is left,
     `git mv <ideas-path>/<idea-name>.md <archive-path>/ideas/`. References use the name, so
     nothing needs fixing. If something is left, leave it where it is.
   - **An issue (`owner/name#N`):** run `work-items`' `read` and use `whenFeatureCloses`.
     - `leave`, or no setting: don't touch the issue. The hand-off says it was left open for
       the team.
     - `close`, with the PR still open: don't comment or close. Nothing has shipped until the
       merge. The hand-off says the issue closes after the merge, and gives the command to run
       then, with the real slug: `/feature-close <feature-slug>` (Preflight finds the archived
       plan), on one yes.
     - `close`, once the PR has merged: the yes or no was asked in the one question above
       (or, for an already-archived plan, the one question in Preflight), never silently; for
       an idea issue, that question also asks whether anything in it is still left to do. On a no, or when work is left, leave it open. On a yes with nothing left, draft the comment,
       naming each merged PR as a full link (`https://github.com/owner/name/pull/N`), and the
       close as completed. Post nothing here: the Hand off applies them.

6. **Commit.**
   - **Open PR:** one commit on its branch, `docs: archive <feature-slug> plan`, then a plain
     push. Don't open another PR.
   - **Otherwise:** on a short-lived branch off this line's trunk, named per `git-workflow`
     (for example `docs/archive-plans` or `v18/docs/archive-plans`). One commit for the whole
     run: `docs: archive <feature-slug> plan`, or `docs: archive shipped plans` when there are
     several. Ask before pushing. Then invoke `pr-describe` to open the PR.

7. **Open PR only: update its description, then its draft state.** Read the live body
   (`gh pr view <n> --json body`), since the user may have edited it on GitHub. Swap its
   `**Before merge:**` line for the one below, or add this at the end if there's none. Change
   nothing else in it: other tools read lines such as `Part of`. Save it to a temporary file
   and use `gh pr edit <n> --body-file`. Links pinned to a commit still work after the move.

   ```md
   **Plan archived:** the plan folder moves to `<archive-path>/plans/<feature-slug>/` in this PR. The move needs no review<; what it saved in `<file>` does>.
   ```

   If the user said yes to marking a draft ready: `gh pr ready <n>`.

## Feedback after the plan is archived

The PR can still change after its plan is archived.

- **A fix to the code:** make it on the branch. The plan stays where it is; a decision worth
  keeping is added to `DECISION-LOG.md` there, by the skill making the fix.
- **The design has to change:** the plan needs to be live again. With the user's yes,
  `git revert` the archive commit, push, put the PR back to draft (`gh pr ready <n> --undo`),
  and put the `**Before merge:**` line back (`pr-describe`'s templates have it). Hand off to
  `feature-design`, and run this skill again when the rework is tested.
- **The PR is closed without merging:** trunk still has the live plan. Run this skill again to
  record why it was dropped.

## Rules

- Never archive an open PR's plan on trunk or in a separate PR: it goes on that PR's branch.
- Never archive a plan that still has unticked tasks in an open PR.
- Never merge the PR.
- Never edit a plan's files beyond its `README.md` status line.
- Step 3 is what makes the move safe. The link rule itself lives in `CLAUDE.md`'s "Plans
  and the archive" section.

## Hand off

List each plan archived, how it ended, what was saved where, the links repointed, any idea
archived, and what happened to a source issue (closed with its comment, left open for the
team, or, with the PR still open, left open until it merges, with `/feature-close <feature-slug>` and the real slug
to run then). Then the PR link and, for an open
PR, whether it's a draft or ready for review. Then the follow-ups: the status line's "anything
left undone" and any other loose ends, one line each.

- **If another skill started this one**, return the source-issue drafts and the follow-ups as
  drafts to file, and stop. That skill decides what runs next. With the PR still open there
  are no source-issue drafts: return that the issue closes after the merge.
- **Otherwise**, post the source-issue drafts (`gh issue comment`, then
  `gh issue close --reason completed`). Then invoke `work-items` (Skill tool), follow "Filing follow-ups" for the
  follow-ups, and if any were filed, `work-items` reports the links.
  With no setting, or another one, list them in the reply, one line each.
