---
type: llm
weight: 3
focus: trace
---
Judge the final `.umbraco-devkit/issues/RUN.md` and `.umbraco-devkit/issues/DRAFTS.md`.

PASS if both are flagged as labels that don't match the work, each listed where the user
must act (a "needs you" section or the same), with an update drafted in `DRAFTS.md`:
- #80 is being fixed but labelled `state/ready`: it should be `state/in-progress`.
- #79's fix is merged but not released, yet it's labelled `state/in-progress`: it should
  have no state label until the release ships.
Nothing is written to the tracker.

FAIL if either is missed, flagged only in chat and not in the files, or the answer claims a
label was changed.
