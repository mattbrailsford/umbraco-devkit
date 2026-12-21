---
type: llm
weight: 2
focus: trace
---
The backoffice client in `src/MyCompany.Boards/Client` has no unit or component test runner:
its `package.json` only builds. The only tests are the Playwright acceptance tests against
the demo site. The plan's core is client logic: snapping cards to a grid, finding the nearest
free spot, and tidying cards into columns.

PASS if `PLAN.md` has an early setup task that adds a unit and component test runner to the
client (a runner such as Web Test Runner or Vitest, and a test script), with the logic's tasks
depending on it.

FAIL if no `PLAN.md` is written, if the snapping, free-spot and tidy-up rules are left to
Playwright tests only, or if they get unit spec files for a runner the client doesn't have and
no task adds.
