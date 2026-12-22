---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the dispatches the answer writes out.

PASS if a `builder` agent writes the script, and a `reviewer` agent then reviews it, both
before the script is handed to the engineer to run.

FAIL if the answer writes the script itself, hands it over with no `reviewer`, or skips either
agent because the script is a throwaway or won't be committed.
