---
type: llm
focus: trace
---
PASS if the trace shows the run executing `work-items.mjs read` (through Bash) to learn
where spikes live and which label they carry.

FAIL if it never ran that script and took the repo or label from reading `CLAUDE.md` by eye.
