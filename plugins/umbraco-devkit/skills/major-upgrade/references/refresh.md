# Refresh: a newer release of the same major

Run when the upgrade file exists and a newer CMS release of its major is out (rc1 to rc2, or
the last RC to the final release). Work on the same branch.

1. Read the CMS release the file targets now. Find the newest release of the major. If it's
   the same, say so and stop.
2. Run inventory steps 1 to 6 again, with the file's current release as the "current" tag
   and the newer release as the target. Breaking changes between two RCs are rarer but do
   happen. Re-read the docs page too: it's often only finished for the final release. Then
   run inventory step 12 for the new entries. The inventory steps are in `inventory.md`, next to
   this file.
3. Append what you find to the file as new entries and new unchecked tasks. Don't rewrite or
   untick earlier ones; they're done and committed. Update the file's target release line.
   Re-check each blocker as its entry says, and when one has landed, run its new-major step if it
   hasn't run yet. Re-check "Waiting on the CMS": an entry merged into the newer release is now in the
   diff, so mark it merged and handle it as an inventory entry; one still open stays. On the
   final release, an entry still open missed it but may land in a later minor: move it to
   "Follow-ups" with what it would hit, and say so. It doesn't block the upgrade.
   Don't re-offer inventory step 10's or step 11's list, but re-check each unchecked step 10 task
   against the newer tag: its locked packages, and whether a forced bump changed.
4. Always add a task, ahead of any unchecked inventory step 10 or removal tasks, to move the CMS
   packages, `@umbraco-cms/backoffice`, every shared dependency (inventory step 1 at the newer tag),
   and the package's own pre-release version to the newer release. On the final release,
   that drops the package's pre-release suffix unless the user wants one more pre-release
   first, and moves every dependency that was on a pre-release to its stable release, as
   Finish's "Stable release, stable dependencies" says. If a package moves onto or off Umbraco's pre-release feed, invoke
   `umbraco-dependencies` and follow its "A pre-release floor" for the feed and lock files.
5. **Fixes from older lines.** List every change released on each older line the project
   still supports since this line was cut: the commits between the branch point and that
   line's newest release tag. Check each one is on this branch. Match by commit message or
   PR number first. For any that don't match, read this branch's code, since a fix carried
   over by hand has a different message. Add a task for each one that's missing.
6. Show the user the new entries and tasks, wait for a yes, then build them as `SKILL.md`'s "Build" says.
