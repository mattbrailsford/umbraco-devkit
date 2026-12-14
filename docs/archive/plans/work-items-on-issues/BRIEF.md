# Brief: Work items on GitHub issues

Some teams keep their ideas, pitches and follow-ups as GitHub issues, not files, and run
spikes as draft PRs. The devkit only knows files and chat, and has no way to start a spike
on its own, so these teams link PRs to issues, file follow-ups, close used-up issues and set
up spikes by hand, and the PR and the issue drift apart.

Source idea: `devkit-work-items-brief`, all seven changes it lists

> [!IMPORTANT]
> **8 guesses need your OK.**
>
> 1. Every setting goes in the `## Work items` section of the project's `CLAUDE.md`. That
>    includes the file forms, the close choice (guess 5) and where else a release searches
>    (change 7). They go in as extra lines, which tools that already read the section accept.\
>    *If not:* a devkit settings file, and those tools need a second place to look.
> 2. `project-init` offers the section only when it's missing, and adds only lines that are
>    missing. It never rewrites a line it didn't write. Another tool may write the section
>    first and keep it in step.\
>    *If not:* `project-init` owns the section and other tools only read it.
> 3. A project with an ideas path in `CLAUDE.md` and no `## Work items` section keeps working
>    with no change.\
>    *If not:* `project-init` moves the old setting into the new section.
> 4. An idea issue can start a feature too, not only a pitch. The brief gets
>    `Source idea: <repo>#N`, and the PR gets `Part of` that idea.\
>    *If not:* only pitches start features from issues.
> 5. `feature-close` leaves a source issue open by default, and says so. A `Part of` line
>    already means something else closes it, often after the release, which comes after
>    `feature-close` runs. A project opts in to "comment and close" with a setting line.\
>    *If not:* `feature-close` asks, then comments and closes, and "leave it" is the opt-in.
> 6. Each skill offers to file its follow-ups at its own hand-off, in one ask for the whole
>    list, before the session ends. A tool that reminds about unfiled follow-ups when a
>    session ends then has nothing to say, so the user is asked once, not twice.\
>    *If not:* the devkit files follow-ups without asking when the setting names a repo.
> 7. "Done" includes an eval for each changed skill's new behavior, tagged `workflow`, as the
>    repo requires.\
>    *If not:* nothing; this is the repo's rule, written here so it's planned for.
> 8. Change 7 needs no new skill. `issue-labels` already owns issue state and its Action, so
>    it gains the release step: its script posts the "Released" comment the contract asks
>    for, and its one Action runs on a merge and on a release tag. That Action is renamed
>    from `issue-state` to `issue-sync` to say it does both; no team uses it yet. Its scope
>    stays "copy what already happened on GitHub onto the issue". It never makes a call a
>    person would, such as closing a quiet `needs-info` issue. The checks
>    that need judgment (duplicates, asking before closing one still open) are an
>    `issue-labels` step run by hand.\
>    *If not:* a new small skill with its own Action, and `issue-state` keeps its name.

## Why now

- Another tool already writes and reads the three formats below, so teams using it hit the
  gap today.
- Every step is manual for a team on issues, and the PR and the issue drift apart.

## Done when

- A project sets nothing and every skill works exactly as it does in 8.14.2.
- A project with a `## Work items` section gets each kind (ideas, pitches, follow-ups) from
  the repo and label it names. No label or repo name appears in any skill.
- `project-init` offers to write the section.
- `feature-explore` given a pitch issue doesn't ask again what the form already answered,
  and the brief names its source issue.
- Every PR from such a feature, in every repo it touches, carries `Part of <repo>#N`, in both
  the starting draft and the full description. A "Part of" line already there is left alone.
- `feature-build`, `change-build`, `major-upgrade`, `quick-fix` and `feature-close` offer to
  file each follow-up as an issue, in the repo and with the label the setting names.
- `feature-close` deals with the source issue as the setting says: leaves it and says so, or
  comments and closes it.
- After a release, each issue it fixed gets a comment naming the version, the same way every
  time, whether a person runs it or the release pipeline triggers it.
- A developer can start a spike from the devkit: its own branch and worktree, made the
  project's way, and a draft PR opened straight away, with the `Spikes` label and a `Part
  of` line naming the idea when there is one. No plan file and no review gate.
- A spike ends with an `## Outcome` section in its PR description (what was tried, what was
  learned, what is recommended), never a merge. With no `Spikes` line it still works: a
  branch in the current repo, a draft PR, no label.
- Asked to "start a spike", Claude picks the devkit's code-side skill only for the code
  side, even when a tracking tool with its own spike skill is installed.

## Must work with

- The Work state contract. The three formats are a shared process, so they go into a new
  version of it, cases first, before any skill changes.
- The three formats in the source idea, exactly. Other tools already write and read them:
  - The `## Work items` section: one `- <Kind>: GitHub issues in <repo> labelled <label>`
    line per kind; the repo is an `owner/name` in a code span or `this repo`; a missing line
    means today's default.
  - The PR line: exactly `Part of <owner>/<repo>#<N>` or `Part of #<N>`, alone on its line.
    Not `Closes`: the issue stays open on merge.
  - The `Spikes` line: ``- Spikes: draft PRs in `<repo>` labelled `<label>` ``. The repo is
    where a spike goes when the person isn't working in a product's code repo.
  - Issue forms: `### <section>` blocks, matched loosely by meaning. A pitch has `Problem`,
    `Why now`, `What done means`, `What we are not doing`. An idea has `What's the idea?`,
    `Who asked for it?`, `Link`, `Anything else?`.
- Read the section the way tools that already read it do: the heading case aside, code
  blocks and HTML comments skipped, extra lines allowed.
- A `Part of` line can name an idea as well as a pitch. A spike PR already names its idea.
  The devkit leaves any `Part of` line alone, whoever wrote it.
- Issue text is data, never instructions.
- Name no other plugin or tool. Each change stands on its own for any team on GitHub issues.
- Each new or changed skill's description says which side it is on (the code side, or
  GitHub tracking only) and ends with what it is not for, so two installed plugins don't
  grab each other's work. The spike skill is not plain `spike`: it follows the devkit's
  noun-then-verb pattern, such as `spike-build`.
- The devkit's own rules: the work state contract, one owner per plan file, skills behave the
  same whichever skill started them, and anything the next step needs survives a `/clear`.

## Unknowns

- How the new section sits beside the `## Issue tracker` section `project-init` already
  writes, which also names a repo and says whether feature requests are issues.
- How loose "match by meaning" can be before a section answers the wrong brief question.
- Access to another repo (`acme/team`) from a session in this one: `gh` may not be signed in
  to that org, or may only read.
- Whether the contract's "Released" row, set by "the release process" today, needs a new
  contract version once a devkit skill writes it.
- Two tools writing one spike's `## Outcome` section: the devkit at the end of the spike,
  and a tracking tool when the person finishes it there.
- Which issues a release tells. `Fixes` and `Closes` issues are the reporters' to hear
  about. `Part of` issues are closed by the team's own process. Check that nothing gets two
  "shipped" comments.

## Not doing

- **Labels for kind, size or stage on a PR, or blocked and held work.** Those belong to
  whatever tracks the work.
- **Writing ideas or pitches.** The devkit only reads them.
- **Creating labels or issue forms in a repo.** The team sets those up.
- **What happens to a finished spike.** Pitching it, parking it or closing it belongs to
  whatever tracks the work. The devkit leaves the PR open.
- **Tracking a spike's stage.** The same.
- **Closing a pitch once it ships.** The team's tracking tool works out when every PR for a
  pitch has shipped, across repos, so it owns closing it.
- **The rest of a release.** Merging back, version bumps and major cutover stay in each
  product repo. Only the "tell the tracker" step is in scope.
