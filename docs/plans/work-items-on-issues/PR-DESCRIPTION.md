> [!IMPORTANT]
> **8 choices were made without you.** Please check each one.
>
> **1. Design: the nine guesses in the architecture**\
> Plan said: ARCHITECTURE.md opens with its own callout, "9 guesses need your OK".\
> Built: [the callout and what was built from it](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/docs/plans/work-items-on-issues/ARCHITECTURE.md#L13)
>
> - **A. Read the callout, keep the guesses that are right** *(recommended)*
> - B. Tell me which guess to change and I will rework that part
>
> **2. Design: the three guesses in the spec**\
> Plan said: SPEC.md opens with its own callout, "3 guesses need your OK".\
> Built: [the callout and what was built from it](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/docs/plans/work-items-on-issues/SPEC.md#L4)
>
> - **A. Read the callout, keep the guesses that are right** *(recommended)*
> - B. Tell me which guess to change and I will rework that part
>
> **3. Design: ARCHITECTURE and SPEC still name `feature-close`**\
> Plan said: `feature-close` closes a source issue and archives the plan.\
> Built: [`feature-close` is gone; `pr-ready` and `plan-archive` replace it](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/docs/plans/work-items-on-issues/ARCHITECTURE.md#L103). The two files still name it, as history.
>
> - **A. Leave them as history** *(recommended)*: `feature-design` owns these files, and the decision log records the change.
> - B. Edit them to name `pr-ready` and `plan-archive`
>
> **4. Behavior: a spike's opening PR body is written by `spike-build`**\
> Plan said: Nothing about who writes a spike's PR body.\
> Built: [`pr-describe` now says it covers every PR except a spike's opening body](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/plugins/umbraco-devkit/skills/pr-describe/SKILL.md#L15). `git-workflow` names the same exception.
>
> - **A. Keep the exception** *(recommended)*: `pr-describe` needs a plan or a diff, and a new spike has neither.
> - B. Teach `pr-describe` a spike style and drop the exception
>
> **5. Behavior: `spike-build` edits the PR body at its end with no ask**\
> Plan said: Nothing about asking before the body is edited.\
> Built: [End step 2 runs `gh pr edit --body-file`](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/plugins/umbraco-devkit/skills/spike-build/SKILL.md#L64). The one ask is whether to mark the PR ready.
>
> - **A. Edit with no ask** *(recommended)*: the body is the spike's own, and the Outcome is shown before the ready question.
> - B. Show the Outcome and ask before editing
>
> **6. Behavior: a bare `Part of #N` fails when there is no GitHub origin**\
> Plan said: Nothing about a repo with no GitHub origin remote.\
> Built: [`work-items.mjs` exits 1 with "can't tell which repo a bare #N means"](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/plugins/umbraco-devkit/skills/work-items/scripts/work-items.mjs#L151)
>
> - **A. Fail loudly** *(recommended)*: a dropped link would go unnoticed.
> - B. Skip the line and warn
>
> **7. Behavior: an empty pitch or idea section is an open question**\
> Plan said: "Assume, then show" for gaps.\
> Built: [`feature-explore` asks about an empty Problem, Why now, Done when or Not doing](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/plugins/umbraco-devkit/skills/feature-explore/SKILL.md#L100)
>
> - **A. Ask** *(recommended)*: an empty section means the pitch isn't ready.
> - B. Assume, then show, like any other gap
>
> **8. Behavior: `change-build` commits the filed follow-up links to the PR branch**\
> Plan said: Nothing about recording what was filed.\
> Built: [the link goes beside its Follow-ups line and is pushed to the open PR](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/plugins/umbraco-devkit/skills/change-build/SKILL.md#L197)
>
> - **A. Commit and push the links** *(recommended)*: the archive step can then tell what is filed.
> - B. Keep the links in chat only

## Why the change

Teams that keep ideas, pitches and follow-ups as GitHub issues, and run spikes as draft PRs, can now do all of that through the devkit, and the PR and its issue no longer drift apart.

**Before merge:** once you've tested this, run `/pr-ready` to archive its plan and mark this ready for review.

## How to verify

1. Run `scripts/check-skill-scripts.sh`. You should see every script test pass, including the new `test_work_items.py` and `test_ready_merge.py`.
2. Run `scripts/check-contract.sh`. It should say the pinned Work state contract (1.6) is current.
3. Run the other check scripts listed in `CLAUDE.md` (`check-skill-refs.sh`, `check-skill-wiring.sh`, `check-version.sh`, `check-frontmatter.sh`, `check-skill-callers.sh`, `check-evals.sh`, `eval-coverage.sh --check`). All should pass.
4. In a scratch project with a `## Work items` section in `CLAUDE.md`, ask Claude to run `/quick-fix` on a small bug that has a same-bug place elsewhere. It should offer to file that follow-up in the one closing question, and file nothing before your yes.
5. Run `/pr-ready` on a draft PR with a plan folder. It should ask one question, archive the plan on the branch, and stop at ready unless you asked to merge.
6. Check `plugin.json`: the version is 9.0.0.

## Good to know

- `feature-close` is removed. `/pr-ready` (run once after local testing, before merge) and `/plan-archive` replace it. Existing projects should update their `CLAUDE.md` pipeline line; a `project-init` rerun offers this. Major bump to 9.0.0.
- `pr-ready`'s ready, checks, merge order runs through a script (`skills/pr-ready/scripts/ready-merge.mjs`) after evals showed the model skipping steps.
- Evals (sonnet judge), scores in `docs/eval-scores.json`: spike-build-end 1.00, pr-ready-unfinished-plan 1.00, quick-fix-files-followups 1.00 (after fix), pr-ready-source-left-open 0.96.
- Evals run before a grader fix and not rerun: spike-build-start 0.88, pr-ready-asks-first 0.60, pr-ready-merges-after-checks 0.81, plan-archive-shipped-plan 0.67. pr-ready-closes-source 0.73 ran before the skill fix in 0248084 and was not rerun.
- Written and reviewer-checked but not recorded in `docs/eval-scores.json` (budget): feature-build-files-followups, feature-design-probe-not-spike, feature-design-spike-conflict, feature-explore-from-pitch-issue, feature-explore-pitch-from-spikes, feature-explore-spike-outcomes, issue-labels-after-release, issue-resolve-files-followups, major-upgrade-files-followups, plan-archive-committed-plan, pr-describe-part-of, pr-ready-change-file, pr-ready-keeps-current-description, pr-ready-quick-fix-no-plan, pr-ready-two-version-lines, project-init-work-items-kept.
- The cross-repo `Part of` path and R25 were tested offline only.
- `plan-archive` and `pr-ready` clear the state label as Work state contract 1.6 says (unchanged). The usage comment near line 18 of `issue-labels.mjs` says a bare PR number means "this repo", but the code uses the tracker repo. Left as is; worth a follow-up.

## Change outline

The flow of a work item through the devkit:

![Work item flow](https://github.com/mattbrailsford/umbraco-devkit/blob/61f418c667a64aa4dc9323a18284fda1a9c6625f/docs/plans/work-items-on-issues/diagrams/work-item-flow.svg?raw=true)

New and removed skills and scripts:

```diff
 plugins/umbraco-devkit/skills/
+  work-items/SKILL.md                 where ideas, pitches, follow-ups live; Part of lines
+  work-items/scripts/work-items.mjs   parses the `## Work items` section and Part of lines
+  spike-build/SKILL.md                starts and ends a spike as a draft PR
+  pr-ready/SKILL.md                   archives the plan, marks ready, merges only when asked
+  pr-ready/scripts/ready-merge.mjs    ready, then checks, then merge, in a fixed order
+  plan-archive/SKILL.md               archives a dropped or already-shipped plan
-  feature-close/SKILL.md              replaced by pr-ready and plan-archive
 issue-labels/templates/
-  issue-state.yml
+  issue-sync.yml                      merge step and release step, one Action
```

Skills that now file follow-ups through `work-items`:

| Skill | Change |
|---|---|
| `quick-fix`, `change-build`, `feature-build`, `major-upgrade`, `issue-resolve` | Offer to file follow-ups in their closing question |
| `feature-explore`, `feature-design` | Read a pitch or idea issue; read spike Outcomes; design's old "spike" is now "probe" |
| `pr-describe` | `Part of` and `Closes` lines, a described-at marker |
| `issue-labels` | Release step, contract 1.6 release comments and labels |
| `project-init` | Offers the `## Work items` section |

<details>
<summary>Checked and fine (6)</summary>

- Contract 1.4 lets the dev tool apply a label a Work items line names, including `kind/*`.
- Contract 1.6 release rules (one comment per issue, previous-tag rules, duplicate handling, per-commit concurrency group) were decided by you.
- `sync-release` with no earlier release tag posts nothing and says so.
- `issue-state` and `plan-drop` are allowlisted in `scripts/skill-ref-allowlist.txt` as old names in the plan's history.
- The design phase's old "spike" was renamed "probe"; no name a user types changed.
- No Must fix items: the build log shows every task reviewed to PASS and all check scripts green.

</details>

<!-- described-at: 61f418c667a64aa4dc9323a18284fda1a9c6625f -->

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01V2t3ciKcaWm2qarcckmqda
