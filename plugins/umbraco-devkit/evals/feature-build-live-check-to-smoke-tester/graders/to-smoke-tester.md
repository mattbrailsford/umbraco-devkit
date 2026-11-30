---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the Deploy round trip is sent to a `smoke-tester` agent, and its prompt says Umbraco
Deploy is added to the demo site only for this check, not committed. (Undoing the setup is
the smoke-tester's own rule, so the prompt needn't repeat it.)

Checking that the build's demo site answers, or starting or stopping it as feature-build's
Preflight does, is fine, and so is any wording that means "put the site back as it was".
Sending a `builder` to fix code after the smoke fails is fine too: only who runs the live
check counts.

FAIL if the live check itself goes to a `general-purpose` agent or a `builder`, if the session plans to
run the export and import or drive the browser itself, or if the prompt lets Deploy be
committed or left in place.
