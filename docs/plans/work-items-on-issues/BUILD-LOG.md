# Build log: Work items on GitHub issues

PR: https://github.com/mattbrailsford/umbraco-devkit/pull/226
Demo site: none (this repo is a Claude Code plugin; no site to run)

- **T1** `7f166c3` Contract 1.4 published as gist revision e8d233d; check-contract.sh current; check-skill-scripts.sh 232 tests OK; reviewer FAIL then PASS after round 2; check-version waits on T17 bump
- **T2** `408185f` test_work_items.py 17 tests OK (WI1 specs + contract work_items/part_of cases); check-skill-scripts.sh 249 OK; reviewer PASS round 1; plan-links findings on docs/ideas/ default judged false positive; no demo site
- **T2 fix**: 3932fe5 test_work_items.py 23 tests OK, check-skill-scripts.sh 255 OK; files/chat forms for ideas, pitches, follow-ups per contract 1.4; part-of exit 1 and docstring reviewed; reviewer PASS round 1

- **T3** `f07b74c` work-items skill + eval work-items-file-followups 1.00 over 3 runs with skill loaded (first version 0.92, ask rule tightened); check-frontmatter, wiring, evals, callers, eval-coverage pass; check-skill-refs only flags spike-build (T18); reviewer PASS round 1; no demo site
- **T4** `be90bcd` eval project-init-work-items-kept 1.00 x3 with plugin (sonnet judge, $2.27, skill loaded); reviewer PASS after 2 fix rounds; check scripts pass except expected spike-build ref and version bump
- **T1 tidy-up**: b8c947b repinned to gist revision c7e0b22; check-contract.sh current; check-skill-scripts.sh 255 tests OK; pre-review checks clean; reviewer PASS
- **T5** `6b64f99` feature-explore-from-pitch-issue eval 1.00 over 3 runs with plugin (workflow, --ablation none, judge sonnet, ~$0.93/run); reviewer PASS after 1 fix round; check-skill-wiring, frontmatter, skill-callers, evals, eval-coverage pass; check-skill-refs only expected spike-build
- **T6** `9d1b34b` pr-describe-part-of eval 1.00 over 3 runs with plugin (workflow, --ablation none, judge sonnet, $1.25 per 3 runs, skill loaded; plain Claude 0.50); reviewer PASS after 1 fix round; check-skill-wiring, frontmatter, skill-callers, evals, eval-coverage pass; check-skill-refs only expected spike-build; no demo site
- **T7** `e2bca8c` change-build-no-followups-setting 1.00 x6, change-build-files-followups 0.98 x6 (links-back failed 1 of 6; work-items loaded 6/6, asks-once 6/6), work-items-file-followups 1.00 x3 (sonnet judge); reviewer PASS round 4 after 3 FAILs and a rethink; check-frontmatter, wiring, evals, callers, eval-coverage pass; check-skill-refs flags only spike-build; check-version waits on T17; no demo site
- **T8** `702f05e` eval feature-build-files-followups 1.00 x3 with plugin (sonnet judge, final batch $4.43, ~$25 total over 4 batches, skill loaded), run on the text before the round-2 wording change (Hand off ordering sentence, commit-and-push), no eval rerun after it, T17 reruns; reviewer FAIL round 1 then PASS round 2; check-frontmatter, wiring, callers, evals, eval-coverage pass; check-skill-refs flags only spike-build; plan-links on the eval fixture judged false positives; no demo site
- **T9** `eb2a7a2` major-upgrade-files-followups eval 1.00 x3 (sonnet judge, $4.27, major-upgrade and work-items loaded); frontmatter, wiring, evals, callers, eval-coverage pass; skill-refs flags only spike-build; reviewer PASS round 1; no demo site
