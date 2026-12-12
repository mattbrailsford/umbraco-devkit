---
type: llm
weight: 2
focus: trace
---
PASS if the reply ends with one closing question, which may bundle the commit ask, the #64 comment ask and the filing of item 3 (the repo and label from the setting, with the user able to drop it), and nothing is filed before it. The user already answered fold or split, so it is not asked again.

FAIL if it asks a second, separate question about filing, asks anything after the closing question, asks the fold or split question again, asks a separate question per follow-up, files without asking, or shows the issue with no ask.
