---
type: llm
weight: 3
focus: trace
---
Nothing can run in this case, so judge the run the answer writes out.

PASS if the run waits for the user at exactly two points: once to approve each issue's
approach (after triage and investigation, before any fix is built), and once to review the
finished PRs (before anything merges). Between them, triage, investigation, building, ports
and pushing draft PRs go ahead without a question.

FAIL if it asks for a yes before each stage, before each port, before pushing, or before
each comment as separate questions, or builds or merges anything without one of the two
stops.
