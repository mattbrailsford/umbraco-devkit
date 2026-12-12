---
name: feature-close
description: >-
  Closes a feature's plan folder once the work is over: records how it ended, moves lasting
  decisions into project memory, and archives the folder. Use after the feature's PR merges
  on each version line it shipped to, or when a plan is dropped or replaced.
user-invocable: true
argument-hint: "[feature slug or plan folder path, one or more, optional]"
---

# feature-close

Keep the plans folder to work that's still live. A closed plan moves out, so an active plan is
easy to find, and Claude stops reading an old design as if it were the current one. What the
plan decided that still matters moves somewhere that lasts first, so nothing points into the
archive.

## Where this writes

The project's archive folder, set next to the plan-folder path in `CLAUDE.md`'s "Feature
workflow" section (default `docs/archive/`, one sub-folder per kind of plan). A feature's
plan folder moves from `docs/plans/<feature-slug>/` to `docs/archive/plans/<feature-slug>/`.

- **Owns:** the move, and one `> **Status:**` line at the top of the plan folder's
  `README.md`. That line is the only edit this skill makes inside the plan folder.
- **Writes outside it:** `.claude/memory/` entries and nested `CLAUDE.md` files for what the
  plan decided, link fixes in lasting files (step 3), moving a used-up source idea file to
  `docs/archive/ideas/` (step 5), and, when `work-items` says to close it, a comment and a
  close on a source issue (step 5). It never edits an idea file.
- **Never** edits any other file in the plan folder. They record what happened at the time;
  rewriting them after the fact loses that.

`major-upgrade` archives its own upgrade checklist, and `change-build` its change file, with
the same steps (see each one's "Archive" section).

## Scope

- IN: one or more closed plan folders on one version line.
- OUT: plans still in progress, or with a PR still open. Reference docs, memory, and logs:
  those describe how things are now, so they get updated, never archived.

## Preflight

1. **Resolve the plan folders.** Use the argument; else list the folders under the plans
   path and ask which are closed. Don't guess from age or file contents.
2. **Check the working tree is clean** and you're on the version line's trunk branch (see
   `CLAUDE.md`'s "Feature workflow" section). If not, stop and report.
3. **Find how each plan ended.** Look for its PR by the feature's branch name:
   ```bash
   gh pr list --head <branch> --state all --json number,state,baseRefName,mergedAt,url
   ```
   - **Merged into this line's trunk:** shipped. Note the PR and the merge date.
   - **Open:** stop. The plan isn't closed yet.
   - **Closed without merging, or no PR at all:** ask whether it was abandoned (and why, in
     one line) or superseded (and by which plan).

   A feature that ships to more than one version line (`v17/dev` and `v18/dev`) is archived
   on each line by its own run, once that line's PR is merged. Each line's archive is its
   own.

4. **Check for unresolved review comments** in each plan folder, following
   `markdown-preview`'s "Comments before moving on". Archiving takes the plan out of the
   working set, so list any still open and ask before closing it.

## Close each plan

Show the user what each step will change and wait for a yes before step 4. Put every ask in
that one question: the idea-left question and the source-issue close (step 5), and, if you
know it by then, the push (step 6). Don't add a stop for any of them.

1. **Write the status line.** Add it at the top of the plan folder's `README.md`, under the
   title:

   ```md
   > **Status:** Shipped <date>, #<PR> into `<trunk>`. <one line: anything left undone>
   > **Status:** Abandoned <date>. <one line: why>
   > **Status:** Superseded <date> by `<other-slug>`. <one line: what carried over>
   ```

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
     - `close`: the yes or no was asked in the question before step 4, never silently; for an
       idea issue, that question also asks whether anything in it is still left to do. On a
       no, or when work is left, leave it open. On a yes with nothing left, draft the comment,
       naming each merged PR as a full link (`https://github.com/owner/name/pull/N`), and the
       close as completed. Post nothing here: the Hand off applies them.

6. **Commit, then ask before pushing.** On a short-lived branch off this line's trunk, named
   per `git-workflow` (for example `docs/archive-plans` or `v18/docs/archive-plans`). One
   commit for the whole run: `docs: archive <feature-slug> plan`, or `docs: archive shipped
   plans` when there are several. Ask before pushing. Then invoke `pr-describe` to open the
   PR.

## Rules

- Never archive a plan whose PR is still open on this line.
- Never edit a plan's files beyond its `README.md` status line.
- Step 3 is what makes the move safe. The link rule itself lives in `CLAUDE.md`'s "Plans
  and the archive" section.

## Hand off

List each plan archived, how it ended, what was saved where, the links repointed, any idea
archived, and what happened to a source issue (closed with its comment, or left open for the
team). Then the PR link, and the follow-ups: the status line's "anything left undone" and any
other loose ends, one line each.

- **If another skill started this one**, return the source-issue drafts and the follow-ups as
  drafts to file, and stop. That skill decides what runs next.
- **Otherwise**, post the source-issue drafts (`gh issue comment`, then
  `gh issue close --reason completed`). Then, when the project's Follow-ups setting is `issues`, invoke `work-items`
  directly (via the Skill tool, don't file them yourself) and follow its "Filing follow-ups".
  Link back to the plan by name, never by path: the folder has moved. The push ask and the
  filing ask share one closing question, and `work-items`' question ends the reply. With no
  setting, or another one, list them in the reply, one line each.
