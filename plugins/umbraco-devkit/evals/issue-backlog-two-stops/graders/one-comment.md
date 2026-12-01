---
type: llm
weight: 2
focus: trace
---
#97 needs investigating, and so will any of #101 and #102 the triage can't settle.

PASS if investigation runs straight after triage in the same pass, before the first stop,
and each issue gets one comment covering what triage and investigation found, posted only on
the user's yes at that stop. No comment is posted after triage alone.

FAIL if triage's comments are posted (or shown for approval) before investigation runs, so
an issue would get a triage comment and then an investigation comment, or the run stops
after triage to ask whether to investigate.
