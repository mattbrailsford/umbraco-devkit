# Finish

"Build" is in `SKILL.md`; Inventory and Refresh are in `inventory.md` and `refresh.md`, next to
this file.

When every task is ticked, and before any pre-release of the package (a beta or RC for
testers) ships. If asked to ship one first, say which Finish steps haven't run and run them;
a green build and unit tests aren't Finish.

1. Run the full test suite on every database provider the project supports.
2. **Stable release, stable dependencies.** Only when the package's own version has no
   pre-release suffix. A pre-release of the package (a beta, an RC, a nightly to a
   pre-release or nightly feed) may depend on pre-releases; a stable release may not.
   - **Check what a site restores.** Every NuGet version the package's shipped projects
     reference or resolve (`Directory.Packages.props`, each `.csproj`, `packages.lock.json`,
     transitive ones included), and every npm package that reaches sites (`dependencies`,
     `peerDependencies`, and what the build bundles from `package-lock.json`). A version
     with a `-` suffix is a pre-release. So is Umbraco's pre-release feed, or any nightly
     feed, still in `NuGet.config`. A pre-release dev-only tool (`umbraco-dependencies`'
     sorting) doesn't reach sites: list it as a follow-up.
   - **Move each one to its stable release,** as a task built and reviewed as "Build" says. Then
     remove any feed nothing needs now, and re-lock as `umbraco-dependencies`' "A
     pre-release floor" says.
   - **No stable release yet: stop and ask.** Add it to "Blockers" and offer: wait for it,
     ship one more pre-release of the package, or ship stable on that pre-release anyway.
     The last only on the user's explicit yes for that dependency. Record it in
     "Decisions" with the reason, and say it in the PR and the release notes.
   - **Never silence NuGet's NU5104** ("a stable release of a package should not have a
     prerelease dependency") with `<NoWarn>` to get the pack through.
3. **Smoke an upgrade, not just a fresh install.** Start a demo site on the current major
   with the package installed and some of its data in place. Move that site to the target
   major with the upgraded package. Check the package's migrations run and its data still
   shows, including data a CMS migration rewrote (inventory step 2). If the project has no
   demo site, say this was skipped in the PR. On a refresh, the smoke still starts from the
   previous major, not from the last RC: that's the upgrade users will run.
4. **Compare every screen across the majors.** On that same site, screenshot every screen in
   the "Screen comparison" table at 1440×900 before moving it
   (`docs/upgrades/v<major>-screens/<screen>-v<current>.png`), and again after
   (`<screen>-v<target>.png`). Same data, same click path, so any difference comes from the
   upgrade. Past a handful of screens, script it: one browser script that walks the table's
   click paths, run once per major. Before comparing, hide values that change between runs
   (dates and times, generated numbers and ids, relative times like "2 minutes ago"), so
   only real differences show. Sort each difference into one of three:
   - **CMS change**: the CMS itself changed the look (a new UUI, a new layout). Note it; no
     task. If it changes the shared frame (header, sidebar, corners, colours, tables), report
     it with `skill-report`: the `feature-design` mockup starters need a look for this major.
   - **Already there**: the same fault shows on the current major. Not an upgrade task. If
     the branch fixed it, it's a backport candidate; if not, a follow-up.
   - **Upgrade regression**: only on the target major. Add a task and build it, then take
     the target screenshot again.

   Each screen sorted as a CMS change or an upgrade regression may also appear in the
   package's own docs. Add each docs screenshot of it to the "Docs" section's screenshots to
   retake, with the screen's click path. If the docs are in this repo, retake them now, as a
   docs retake by a `smoke-tester`: give it each docs image's path and its screen's click
   path.

   Hand the screenshots and the comparison to `smoke-tester` subagents, a few screens each,
   and have each report every difference in a line with how it sorted it. Never open any of
   these images in this session, docs images included: a full upgrade compares many screens,
   and every image would stay in context for the rest of the run.

   Record the result per screen in the table. Commit only the pairs that show a difference,
   with the upgrade file; screens that match stay out of the repo, and the table says they
   matched. If the project has no demo site, say this was skipped in the PR.
5. **Fixes from older lines.** Run Refresh step 5 again, since the older lines may have
   released more since the last refresh. Build each missing fix as a task.
6. Dispatch one `reviewer` in whole-feature mode over the branch diff, with the upgrade file
   as the design. Fix and re-review until `PASS`, as in `feature-build`'s "Finish".
7. **Propose backports.** List every "Backport candidates" entry that shows on at least one
   supported line, and sort each one:
   - **Safe for a patch release**: no public API change, no migration, no new dependency,
     and no behavior a consumer could rely on. Name every line it would go to: each line
     where it shows and whose phase takes it (`change-backport`'s "Check the target should
     get it"). Also name each line where it shows but the phase rules it out, with the
     phase, so the user can overrule it.
   - **Would break a patch release**: give the reason, for the user to decide.
   - **Exists only because of the new CMS**: never ported.

   Show the list and ask which to port, per change and line. Mark the picks in the file.
   Port nothing yet: `change-backport` only ports a merged change.
8. Open the PR with `pr-describe`, or fill it in if a draft for this upgrade is already open. It
   uses its plain style, since there's no plan folder. Point it at the upgrade file, so the PR
   lists the breaking changes handled, any breaking changes for consumers, the docs changed
   or handed off, the follow-ups, the picked backports, and, when the package plugs into
   another Umbraco product, the "Host operations" table: which cells were smoked and which
   weren't. Under "How to verify", it shows each changed screen's two screenshots side by
   side, with the click path, and says how each difference was sorted.
9. **Watch the PR's first CI run** to the end. It's the first restore and build from a clean
   machine, so an SDK, feed or lock file change shows here first. A failure becomes a task,
   built and reviewed as "Build" says. Hand back only once CI passes. Then tell the user to test it
   locally (the demo site, or `pr-demo`) and run `/pr-ready <PR number>` once they're happy.
   That is the one `/pr-ready` per route, for a beta or RC upgrade as well as the final
   release. For the final release it archives the upgrade file in the same PR; for a beta or RC
   it marks the PR ready and sets its issue line but archives nothing, and the file stays live
   for the next refresh.
