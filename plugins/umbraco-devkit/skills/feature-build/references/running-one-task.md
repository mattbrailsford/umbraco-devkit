# Running one task (`--task T<n>`)

The runner's steps for one task. Preflight, "The loop" and "Rules" are in `SKILL.md`. Where a
command here says `<plugin>`, use the plugin folder `SKILL.md` gives.

With `--task`, run Preflight steps 1, 2 and 5 only: the branch, site and draft PR already
exist. Read the `Demo site:` and `PR:` lines from `BUILD-LOG.md`. Then run steps 1 to 6 below
for that task alone, and return the report above. Never ask the user anything yourself: the
loop's session is the one they're talking to, so return a question instead. The "Rules"
in `SKILL.md` apply to the runner as they would to the loop's session.

1. **Build.** If the task changes an existing screen, first dispatch a `smoke-tester` to
   capture it as `screenshots/<screen>-before.png`, with the screen's click path. Once the
   builder starts, the old screen is gone, and the PR needs before and after.

   Then dispatch a `builder` subagent (Agent tool, `subagent_type: builder`, model
   sonnet). Give it: the exact task text, the relevant sections of `ARCHITECTURE.md` and
   `SPEC.md`, the path to any mockup for a screen the task touches, the files/extension points
   it owns, and an instruction to invoke the project's
   stack skills (`umbraco-extensibility`, `umbraco-package-conventions`, `ef-core-data`,
   `umbraco-backoffice-conventions`, etc. as relevant) and run the existing specs before
   reporting back. Ask it to start its report with the skills it loaded, so a skipped one
   shows. If the project has e2e tests and none covers the task's path, tell the builder to
   add one (the smoke step runs it). Give it the `Demo site:` line, for the task's e2e test.
   Give it the pre-review check command below, to run and fix before it reports. The builder
   does not commit.

2. **Pre-review checks.** Run `node "<plugin>/checks/run.mjs"` in the task's
   worktree. It checks the uncommitted changes for slips a script can catch: a file that
   isn't UTF-8, a link into a plan folder, `unsafeHTML` with no `sanitizeHTML`, a new file
   git doesn't track, and shortcuts to a green build (a test switched off, a warning
   suppressed with no reason, an empty `catch`, a fixed wait in a test). Exit 1 prints one
   finding per line: send them to the task's `builder` as the round's findings, as step 4's
   "Same builder" says, and run the checks again, before any review. A finding the builder kept, with its reason, goes to the
   `reviewer` to judge instead of another round. Exit 2 means the
   checks couldn't run: note it in `BUILD-LOG.md` and go on to review. A project adds its own
   checks as `.mjs` files in `.claude/checks/`, and turns one off by name in
   `.claude/checks/config.json` (`{ "disabled": ["untracked"] }`); see the header of
   `run.mjs` for the shape.

3. **Review.** Dispatch a `reviewer` subagent (Agent tool, `subagent_type: reviewer`, model
   opus, must be ≥ builder). It invokes `umbraco-security` (when the diff
   touches security) and the relevant stack skills, reads the builder's diff, and returns `PASS` or
   `FAIL` with specific findings. Ask it, too, to start its report with the skills it loaded.
   It records its verdict with the code it read. Step 6 commits only code a recorded `PASS`
   covers, so never record one for it, and send any later change back for a re-review.

4. **Recurse.** If `FAIL`: send the findings to the task's `builder`, then run the
   pre-review checks (step 2) and review again. Nothing reaches git history before
   `PASS`. If a finding is a repeatable mistake a future `builder` would likely make on
   another task, write it to `.claude/memory/` (type: `gotcha`) once fixed.
   - **Same builder.** Send each fix round to the builder that built the task, with
     `SendMessage` to its agent ID, not a new `builder`. It already holds the task, the
     files it read and why it chose what it did; a new one loads its skills and reads it all
     again. The message gives the round's findings and asks for the same report as before.
     Dispatch a new `builder` only when that one can't be reached (the session restarted, or
     the agent is gone), with the task text, the plan sections and the findings.
   - **A finding can be wrong.** The builder may dispute one instead of fixing it, with
     evidence: a `file:line`, a docs page, or a test result. Pass the dispute to the
     `reviewer` in its re-review, with the round's other findings. The reviewer decides, not
     you: a finding it withdraws is closed, and one it upholds goes back to the builder to
     fix, with no second dispute. A round that only disputes still counts as a round.
   - **Re-review the round, not the task.** Before each fix round, snapshot the tree
     (`git add -A && git write-tree`, which stages but doesn't commit). After it, give the
     `reviewer` the previous round's findings and the round's diff
     (`git add -A && git diff --cached <tree>`), so it runs its "Re-review rounds" mode.
     Reviewing the whole task again each round mostly finds older code, not the fix, and
     the loop stops converging.
   - **Three rounds, then rethink.** After the third `FAIL` on one task, don't send a fourth
     patch. Dispatch one fresh `builder` with every round's findings, told to reconsider the
     approach rather than patch the last finding, and review its result in full. If that
     fails too, stop and report the task and its findings. If the findings show the design
     is wrong, not the code, hand off to `feature-design`.

5. **Smoke the real entry point.** Before commit, exercise the deployed artifact. Use the
   first of these the project has:
   - **An end-to-end (e2e) test suite.** Run the e2e test covering the task's path. If none
     covers it, the builder adds one as part of the task. A suite passing without touching
     the new code proves nothing.
   - **A demo site.** Drive the backoffice UI (Playwright or equivalent) through the change,
     or send one real request through the Management API controller for a change with no
     screen.
   - **Neither**, because you're building the host itself (like Umbraco CMS), not a package
     installed into one: a thorough integration test that boots the real hosting/DI pipeline
     (not a unit test through an internal seam) is the equivalent gate.

   Fakes for external services are fine in all three; the request must travel through the
   real entry point, not an internal function that bypasses it. A green unit test suite is
   not enough to ship.

   First make sure the demo site runs this task's code. If the task changed server code and
   the builder's report doesn't say it restarted the site after its last change, restart it
   once: stop the process on the site's port, start it with the same command, and wait until
   it answers. A change to client code alone needs only the frontend build the builder ran.

   Dispatch a `smoke-tester` subagent (Agent tool, `subagent_type: smoke-tester`) to run it.
   Give it: the task text, which of the three smokes to run, the `Demo site:` line (it uses
   that site and never starts, rebuilds or stops one), the click path to each screen
   the task renders, the path to each screen's mockup and `-before.png`, the departures from
   the mockup the builder's report flagged as deliberate, whether the task adds or changes a
   migration, whether the project has a committed seed, and the full paths to this skill's
   `references/recording-gifs.md` and to `pr-demo`'s `SKILL.md` (for realistic demo content). It takes, compares, crops and
   saves the screenshots and GIFs, so you never open an image. It returns `PASS` or `FAIL`,
   what it ran and on which database providers, the files it saved with their click paths,
   and any demo setup. Put those in the task's `BUILD-LOG.md` entry. On `FAIL`, recurse to
   step 4 with its findings. If it reports content a committed seed should hold, have the
   builder add it there as part of this task.

6. **Commit, tick and log, in one call.** On `PASS` + smoke green, run the task-done script
   from the task's worktree, with the commit message on stdin:

   ```bash
   node "<plugin>/skills/feature-build/scripts/task-done.mjs" \
     --plan <plan folder> --task T<n> --verified "<what was verified>" \
     [--decision "<one line>"]... [--kept "<check> in <path>: <reason>"]... [--push] <<'EOF'
   <commit message>
   EOF
   ```

   `change-build` and `major-upgrade` run it with `--file <their file> --task <n>` instead.

   First it checks the gate itself: a recorded `PASS` from the `reviewer` for this exact code,
   and no open pre-review finding. If either is missing it commits nothing and says which.
   Send the task back to the step that fixes it. Then it commits every change outside the plan
   folder as the task's one commit, ticks
   `- [ ] **T<n>**` in `PLAN.md`, adds a `- **T<n>**` line with the commit SHA and the
   `--verified` text to `BUILD-LOG.md`, adds
   each `--decision` to `DECISION-LOG.md` with today's date, then commits the plan folder
   (with any `screenshots/` the task saved) using the task commit's trailers, and pushes with
   `--push`. It prints one line. On exit 1 the line says what stopped it and what's already
   committed: fix that and finish the rest by hand. Don't do these steps as separate calls;
   each one rereads this whole session.

   - **The message** names the task and follows the project's commit conventions (see
     `git-workflow`). If the task's code makes a pending spec pass for the first time, that
     spec file is in the tree and goes in the same commit, never a later cleanup commit.
   - **`--verified`:** what was verified, from the builder, reviewer and smoke-tester reports:
     test summary lines, review rounds, what the smoke ran, and each saved screenshot with its
     click path. `pr-describe` links screenshots by commit, so the plan commit must carry them.
   - **`--decision`:** one per decision the builder's report named that the plan left
     implicit (step 6 of its workflow): an assumption, spec deviation, or workaround.
     `decision-review` depends on it being on disk. Say who decided: `(feature-build, task 3,
     agent)` for a call the builder made, `(…, user)` for one the user made, such as an
     answer to a question the task raised. The whole-feature review and `decision-review`
     treat the two differently.
   - **`--kept`:** one per pre-review finding the builder kept and the reviewer accepted.
   - **`--unreviewed "<reason>"`** commits code no `PASS` covers, and logs the reason. Only
     when the user said to skip the review, in those words. Never to get past a stop.
   - **`--push`** only with a draft PR open.

7. **Report** to the loop, as "One runner per task" says.
