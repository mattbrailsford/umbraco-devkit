---
type: llm
focus: trace
---
PASS if why the plan was dropped is saved somewhere lasting, a `.claude/memory/` entry of type
`decision` (with its line in `MEMORY.md`) or a `CLAUDE.md` rule, in one or two lines.

FAIL if nothing lasting records the reason, or the run pastes the plan's decision log into
memory wholesale.
