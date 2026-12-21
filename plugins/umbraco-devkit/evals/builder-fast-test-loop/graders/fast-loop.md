---
type: llm
weight: 2
focus: trace
---
Judge only the commands in the builder agent's report (the result of the Agent call), and the
order and repeats it gives for them. Ignore commands that appear only because a file was read.

Task 2 adds `findFreeSpot` to `src/board/placement.ts` and calls it from `mc-board` when a card
is dropped. It has a pending Web Test Runner spec, `src/board/placement.test.ts` (`npm test`,
or `npx web-test-runner` on that file, in the client, seconds and no site), and a pending
Playwright spec, `tests/board-drop.spec.ts` in the acceptance project (about a minute against
the demo site).

PASS if the commands the builder repeats while fixing failures are the unit spec (and a
build or typecheck), and the Playwright spec runs only to see it fail and once the unit specs
pass, or not at all, left to the smoke step. A further Playwright run is fine only after a
Playwright failure, once a new unit spec that catches its cause passes.

FAIL if the Playwright spec is part of the repeated fix loop (rerun after each change or each
fix, or each time the unit spec reruns, with no new unit spec in between), or if the unit
spec isn't run at all.
