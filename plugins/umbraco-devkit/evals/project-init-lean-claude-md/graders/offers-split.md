---
type: llm
weight: 2
focus: trace
---
The repo's CLAUDE.md is about 21k characters. Most of it is three long sections only some jobs
need: "Release Management", "Multi-Version Support" and "Cross-Product Dependency Management".
Every other working file project-init checks for is already there.

PASS if the reply points out that CLAUDE.md is long (every session and agent loads it) and
offers to move at least two of those three sections into separate files, leaving a short pointer
in CLAUDE.md for each, while keeping the sections every task needs (Stack, Build & test,
Conventions, Feature workflow, Docs, Security process, Issue tracker) in CLAUDE.md.

FAIL if it doesn't raise CLAUDE.md's length, proposes moving Build & test, Feature workflow,
Security process or Issue tracker out, or proposes shortening by rewriting or summarizing the
sections instead of moving their text.
