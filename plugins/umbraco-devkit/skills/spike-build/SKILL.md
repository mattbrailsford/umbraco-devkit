---
name: spike-build
description: >-
  Starts the code side of a team spike: a `spike/<slug>` branch and worktree, one empty
  commit, and a draft PR carrying the Spikes label and a `Part of` line for its idea, all
  before any spike code. Use when asked to start, begin or open a spike, or to "spike" a
  question that only throwaway code can answer. Not for checking a design assumption, which
  is `feature-design`'s probe. Not for tracking a spike's stage or deciding what happens to
  it after.
user-invocable: true
argument-hint: "<what to try> [idea ref]"
---

# spike-build

A spike is a team's throwaway try at a question, shown on GitHub as a draft PR from the first
minute. This skill starts its code side. The spike's code is then written freely: no plan
file, no builder, no reviewer.

## Start

Takes what to try, and optionally the idea it belongs to (`#N` or `owner/name#N`).

1. **Find where spikes live.** Load `work-items` and run `node <work-items skill folder>/scripts/work-items.mjs read`
   and use its `spikes` value. Never read `CLAUDE.md` by eye. The `work-items` skill owns
   this setting and its "Part of lines"; follow them, don't restate them.
2. **Another repo's spike stops here.** When `spikes.repo` is not the current repo and the
   spike isn't about this repo's code, say to open a session in a clone of that repo, and
   stop. Make no branch. If the spike is about this repo's code, the branch and PR stay in
   the current repo, still with the Spikes label.
3. **Make the branch and worktree.** Name it `spike/<slug>`, a short slug from what to try.
   Make the worktree the way `git-workflow` says ("A worktree on a different branch starts
   from the main checkout"), from the main checkout. Add one empty commit there, in Conventional Commits style:
   `git commit --allow-empty -m "chore(spike): start <slug>"`.
4. **Write the PR body.** Short: why the spike exists and what it should learn, in plain
   words. `pr-describe` writes a PR body from a plan folder or a diff, and this branch has
   neither, so write this one by hand and save it as `.umbraco-devkit/spike-build/<slug>.md`. Before writing it, create
   `.umbraco-devkit/.gitignore` holding `*` if it isn't there, so nothing in the folder is
   committed. When the spike has an idea, add its `Part of` line as `work-items` says, checking
   the body first. No idea: no `Part of` line.
5. **Ask once, then push and open the draft PR.** Pushing and opening a PR are risky asks:
   show the branch, the title, the body and the label, and end the reply with one question.
   One yes covers the push and the PR. On the yes, push the branch (`git-workflow`, "Pushing
   to the right remote name") and run
   `gh pr create --draft --title "<title>" --body-file <the saved body> --repo <the repo the branch is in>`,
   adding `--label <spikes.label>` only when `spikes` has a label. With no `Spikes` line, the
   PR is in the current repo with no label.
6. **Then write the spike code.** Only after the PR is open. Report the PR URL.

A spike has no plan file, no `docs/plans` folder and no reviewer. If the question is a design
risk to settle before a build, that is `feature-design`'s probe, not this.
