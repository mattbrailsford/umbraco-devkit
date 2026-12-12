---
name: issue-resolve
description: >-
  Takes one triaged tracker issue to a fix by the right route: `quick-fix` for something
  small, `change-build` for a clear change across several files, the `feature-*` pipeline
  for anything that needs a design. Drafts the tracker resolution once
  the fix lands. Use once you've decided to act on a triaged issue.
user-invocable: true
argument-hint: <issue ID> [notes on how you want it fixed, optional]
---

# issue-resolve

Bridges a triaged issue into an actual fix, using the mechanisms this plugin already has —
it doesn't write the fix itself. `quick-fix` handles something small, `change-build` a clear
change across several files, and the full pipeline anything that needs a design. Once the fix lands, this closes the loop back on the tracker as a
draft, never a live action.

## Scope

- IN: pull the issue and its triage read, route to the right existing fix mechanism, seed it
  with the issue's content and your notes, draft the tracker resolution once the fix lands.
- OUT: writing the fix itself (that's `quick-fix`'s inline edit, or the `builder` that
  `change-build` and the pipeline dispatch),
  reclassifying an issue that's already triaged, posting or closing anything on the tracker
  without your say-so.

## Preflight

1. Resolve the tracker the same way `issue-triage` does — read `CLAUDE.md`'s `## Issue
   tracker` section. If it's missing, nothing's been triaged yet either; send the user to
   `issue-triage` first rather than re-running that interview here.
2. Resolve the issue ID from the argument. If more than one ID is given, stop — this skill
   resolves one issue at a time. A fix touches code and git history, and running several at
   once against the same working tree is exactly the kind of collision worktrees exist to
   prevent; unlike triage, this isn't a fan-out job.
3. Get a triage read, never moving straight to fixing an issue nobody's actually read:
   - This session already has an `issue-triage` report for it → use that.
   - The issue has no state label (see `issue-labels`' State labels) → invoke `issue-triage`
     (Skill tool) for that one issue first.
   - It has a state label but this session has no report → dispatch one `issue-triager`
     subagent for a fresh read, with the inputs `issue-triage`'s Dispatch section lists.
     Don't change its labels.
4. **A security flag stops everything here.** If the triage read says `security: true`,
   stop and follow `issue-triage`'s Security reports section.
5. **A linked open PR stops the build route.** If the triage read, or a fresh check, shows an
   open PR from the reporter or another outside contributor already attached to the issue,
   don't route to a fix lane below — the fix is already written, not something to build. Hand
   off to `pr-review` with that PR number instead and stop.
6. A `state/needs-info` issue isn't ready. Say what's missing and stop, unless the user's
   notes supply it. Likewise a `state/needs-decision` issue, unless the notes give the
   maintainer's yes, and a `state/blocked` issue, unless the notes ask for a workaround.
7. Capture any notes given in the argument — how the user wants it fixed, constraints,
   anything the triage didn't know. These get folded into whichever lane runs next; they don't
   replace it.

   Notes may also answer this skill's questions in advance: an approved approach and route,
   "push the branch and open draft PRs: yes", the lines to port to, "tracker updates: draft
   only", or how to handle follow-ups. Take each as the user's answer to that question, ask
   nothing it answers, and pass the ones a lane asks about on to that lane in its starting
   material. A question the notes don't answer is still asked. "Tracker updates: draft only"
   means every label change and comment below is drafted and returned, never applied.

## Routing

Use the triage's own read of size (`recommended action`, `likely area`) as the starting call,
but the real judgment stays where it already lives:

- **Cause unknown** — a `state/needs-investigation` issue, whatever the user's notes say, or
  any bug where neither the triage nor the user's notes say what's causing it → invoke
  `investigate-bug` (Skill tool) with the issue first. It hands back its report, a drafted
  issue update, and a suggested route.
  - **Cause proven:** take its route as the starting call below, and pass the report on as
    the lane's starting material. Its drafted notes go into the `state/in-progress` comment
    below, so the reporter gets one comment, not two.
  - **No proven cause:** no lane starts. Show its drafted update, apply it only on the
    user's yes, and stop.

- **Already fixed on another version line** — the cause is proven and a merged commit or PR
  on another line of the package already fixes it → invoke `change-backport` (Skill tool) with that
  commit or PR and the issue's line as the target.
- **Looks small** — a single concern, the kind `quick-fix`'s own scope section describes →
  invoke `quick-fix` (Skill tool) with a description built from the issue's title/body, the
  triage's likely-area finding, the repro, and the user's notes. `quick-fix` still makes its own
  escalation call if the fix turns out bigger once someone's actually in the code; this skill
  doesn't override that.
- **Bigger, but the way to fix it is clear** — several files or more than one new test, no
  design call (`change-build`'s Size test), or `quick-fix` escalates to it → invoke
  `change-build` (Skill tool) with the same starting material as `quick-fix` gets.
  `change-build` runs its own size test and may hand on to either neighbor.
- **Needs a design, or `change-build` hands off** → invoke `feature-explore` (Skill tool) with the
  issue as its starting material: the issue's title and body, the triage's findings, the
  repro, and the user's notes as constraints or success criteria. `feature-explore` owns `BRIEF.md`, so it writes
  the brief from that and only asks about what's still missing. From there the normal pipeline
  runs: `feature-explore` → `feature-design` → `feature-plan` → `feature-build`.

Either way, this skill hands off and waits — it does not write the fix itself. The question
that offers the route also shows the move to `state/in-progress` and its drafted comment,
following `issue-triage`'s Tracker comments section, so one yes starts the lane and moves the
label. Apply the label and comment as the lane starts, before any code. A yes to the route
with the label declined still starts the lane; say the label stays as it was.

Either way, give the lane the bug's repro, as the check the fix must pass: from
`investigate-bug`'s report if it ran, or else from the issue's latest `Notes for the fix`.
If the issue is a bug and neither has one, say so, and let the lane write one before it
changes code (`quick-fix` does this in its own loop).

Either way, ask the lane to fix the cause, not just the reported spot. A reported bug often has
siblings with the same cause (other endpoints missing the same check, other components with
the same pattern), especially when the same kind of bug has been reported before. `quick-fix`
and `change-build` search for them in their own loops. For the pipeline route, include "find other places with
the same cause" in what you hand `feature-explore`, so the brief brings them into scope.
An issue with more than one part goes to one lane whole; split a part off only as
`issue-triage`'s Splitting an issue allows.

## Closing the loop

Once the fix is committed — right after commit for `quick-fix`, or once the PR is open for
`change-build` or the pipeline route:

1. Check the lane reported the repro passing through the real entry point. If it didn't, run
   it now, as `feature-build`'s "Smoke the real entry point" step describes. Don't draft the
   resolution until it passes, unless the user accepts it as not verified end to end; then
   say that in the comment's notes.

2. If the tracker is GitHub Issues in the same repo as the code, `git-workflow`'s `Closes
   #123` convention (in the commit/PR body) closes it on merge, but only when the PR targets
   the default branch. Confirm the reference made it in, and still draft the "Fix landed"
   comment from `issue-triage`'s Tracker comments section, so the reporter hears what
   changed, not just a close. Once the PR merges, `issue-labels`' Label lifecycle says what
   the issue gets: closed as fixed with its state label removed unless the PR carries the
   `Hold label`. Without the `issue-state` Action, run `issue-labels`' script with `check`
   once the user says it merged, and offer its fix.
3. Otherwise — a separate tracker, or a different repo than the source — draft a resolution
   comment following `issue-triage`'s Tracker comments section: what changed for the
   reporter, in their terms, and a link to the commit or PR. Propose a status (resolved/fixed,
   pending release, needs the reporter to confirm) using whatever states that tracker actually
   has; don't invent one it doesn't support.
4. Show the draft to the user. Only post the comment or change the status if they say to —
   same rule as `issue-triage`: a draft is the default output, posting is a separate, explicit
   step.
5. **Ask whether to fold in or split each follow-up.** Gather each follow-up mentioned
   anywhere: the lane's hand-off, review findings left out of scope, the PR description,
   places with the same cause, and the chat. Before changing anything, list them in one
   question, each with a recommendation and its impact: what stays broken if it isn't done
   now, and what folding it in adds to this fix (size, risk, a fresh review). Recommend
   folding it into this fix's PR unless `issue-triage`'s Splitting an issue allows a split,
   and then name the reason. Recommend dropping one only when it isn't worth doing at all.
   On the user's answer, hand the folded ones back to the lane that made the fix, on the
   same branch, and draft each split one with `git-workflow`'s issue template; when the Follow-ups setting is `issues`,
   Hand off invokes `work-items` for the split ones (Skill tool), so don't write issue
   commands yourself. Never leave a follow-up only in a PR description or the chat; it's lost when the
   chat ends. Name each filed one in the "Fix landed" notes' **Left out** field.
6. **Other version lines.** If `CLAUDE.md` lists more than one supported version line and
   the bug exists on another line still in an active phase, offer `change-backport` with
   the fix's commit or PR. When the notes name the lines to port to, invoke
   `change-backport` once per line instead of offering, with the fix's branch as the source
   and the note that the source and its ports are reviewed together, so the ports are built
   now, before the fix merges.

## Rules

- One issue per run. No fan-out, no subagent batch — this writes code, indirectly, via the
  mechanisms it calls, and that only happens on one working tree at a time.
- Never post a tracker comment or change its status without explicit confirmation. Notes
  that say "tracker updates: draft only" mean none is applied here at all.
- Don't change an issue's state label except to `state/in-progress`, or off when it closes
  after the merge, as `issue-labels`' Label lifecycle says, and only on the user's yes.

## Hand off

Report which lane it took (`quick-fix`, `change-build`, the pipeline, or `pr-review` for a
linked PR) and why,
then whatever that lane's own hand-off says. Once code is committed, report the draft tracker
resolution and wait for confirmation before posting it.

- **If another skill started this one** (such as `issue-backlog`'s fix stage), return the
  split follow-ups as drafts to file, once the resolution is posted or declined, or once the
  lane hands off without a fix, and stop. That skill decides what runs next.
- **Otherwise**, when the project's Follow-ups setting is `issues`, invoke `work-items`
  directly (via the Skill tool, don't file them yourself) for the split follow-ups and follow
  its "Filing follow-ups". The post-comment ask, any `change-backport` offer and the filing
  ask share one closing question, and `work-items`' question ends the reply.
