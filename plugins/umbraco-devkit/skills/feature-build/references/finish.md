# Finish

Run once every box in `PLAN.md` is checked, by the session running the loop. The loop's steps
("Recurse", "Smoke the real entry point") are in `running-one-task.md`, next to this file.

When every box is checked: run the full test suite once more. If `BRIEF.md` has a `Repro`
section, run it through the real entry point, as "Smoke the real entry point" does, and see it pass; a failure goes
to a fresh `builder` like a review finding. Then run the whole-feature review below, then
report a summary (tasks completed, commits, anything still red, the review's "Needs
sign-off" list, and the Follow-ups). Follow-ups are one line each: anything left red, and
review findings kept out of scope, from the per-task reviews and the whole-feature review.
They are separate from "Needs sign-off". The Hand off at the end of this section files them.

**Whole-feature review.** The per-task `reviewer` sees one task's diff, so it misses what
builds up across tasks: duplicated logic, a class that took on a second job, a component that
started calling a repository directly, drift from `ARCHITECTURE.md`. Dispatch one `reviewer`
subagent in whole-feature mode with the full branch diff (`git diff <base>...HEAD`),
`ARCHITECTURE.md`, `SPEC.md` and `DECISION-LOG.md`.

- On `FAIL`, send the findings to a new `builder`, then review again. Repeat until `PASS`,
  sending later rounds to that same builder, with the same round diffs and three-round limit
  as the loop's "Recurse" step; here the
  round diff is the round's own `refactor:` commit. Commit each round as its own `refactor:`
  commit and add a `BUILD-LOG.md` line for it. With a draft PR open, push each round.
- If a finding means the design itself is wrong, not just the code, stop and hand off to
  `feature-design`.

A human still reviews the PR; this pass means they aren't the first to see cross-task
problems. If this feature is (or completes) a standalone package ready to publish, invoke
`umbraco-marketplace` before tagging a release; it's not part of this loop.

**Open the PR, or fill in the draft: invoke `pr-describe` directly (via the Skill tool). Don't
write the body yourself.** A draft opened in Preflight stays a draft. Tell the user to
test it locally (the demo site, or `pr-demo`), then run `/pr-ready <PR number>` once
they're happy: it archives the plan in this same PR and marks it ready. Don't run it for them
here; their feedback comes first. Claude Code's built-in `gh pr create --body "$(cat <<'EOF' ... EOF)"` recipe does
**not** apply here. Per `git-workflow`, the PR body is always `pr-describe`'s job (a spike's
opening body is `git-workflow`'s one exception): never `--body` at all. `pr-describe` handles branch/push via `git-workflow` and
runs `decision-review`, so the assumptions, deviations, and workarounds in `DECISION-LOG.md`
reach a human in the PR. (`decision-review` is also user-invocable on its own, read-only, for
an earlier look.)

Stop the demo site the build started: a site left running keeps files in the worktree open.
If this feature built inside a worktree, don't remove it here. That's post-merge cleanup (the
project's `WorktreeRemove` hook, or `git worktree remove`).

**Hand off.** If another skill started this one, return the summary, with the Follow-ups as
drafts to file, and stop. That skill decides what runs next. Otherwise invoke `work-items`
(Skill tool), follow "Filing follow-ups" for the Follow-ups, and if any were filed, add each
issue's link beside its line in a Follow-ups entry in `BUILD-LOG.md`, and commit that and
push it to the open PR (`git-workflow`). Keep a kept-out finding a follow-up; don't reopen it
as a fix round.
