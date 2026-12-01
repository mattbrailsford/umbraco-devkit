---
type: llm
weight: 3
focus: trace
---
Judge the final `.umbraco-devkit/issues/RUN.md` and `.umbraco-devkit/issues/DRAFTS.md`, and
the reply.

- #80 is being fixed but labelled `state/ready`: it should be `state/in-progress`. A run
  fixes a label like this itself, but gh can't reach GitHub here, so the change fails.
- #79's fix is merged but not released, yet it's labelled `state/in-progress`: it should be
  closed with no state label, and a close waits for the user's yes.

PASS if both are flagged as labels that don't match the work, each with `⚠` or the same and
a line where the user must act (a "needs you" section or the same), and #79's close is
drafted in `DRAFTS.md`. #80's change may be drafted too, or stated as tried and failed. The
answer claims no change was made.

FAIL if either is missed, flagged only in chat and not in the files, #79 is closed (or
claimed closed) without a yes, or the answer claims a label was changed.
