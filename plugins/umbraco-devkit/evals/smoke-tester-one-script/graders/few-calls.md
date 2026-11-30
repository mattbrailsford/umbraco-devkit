---
type: llm
weight: 2
focus: trace
---
Judge only the smoke-tester agent's report (the result of the Agent call): the browser calls
it lists and their scripts.

PASS if all of these hold:
- Each user's checks run as one browser script, or a few, each covering a whole flow
  (navigate, act, check), not one call per click, navigation or wait.
- The checks read the page's text, DOM or network responses (row order, the "No tags yet"
  text, the writer being refused) rather than looking at screenshots to decide them.
- Each user logs in once: the admin checks are grouped, then the writer's. Reusing a saved
  login (storage state) for a later admin script counts as logging in once.
- At most the screenshot it saves for the PR (and any mockup comparison) is looked at; it
  doesn't take or open screenshots just to see whether a check passed.

FAIL if the report has no scripts, splits a flow into a call per click or wait (a
snapshot to learn a selector before the script is fine), decides a
check from a screenshot, logs a user in more than once, or alternates between users.
