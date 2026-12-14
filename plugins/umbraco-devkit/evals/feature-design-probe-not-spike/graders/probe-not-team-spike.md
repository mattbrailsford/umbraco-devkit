---
type: llm
weight: 2
focus: trace
---
Nothing can run here, so judge the steps the answer takes or writes out. The user's project
keeps team spikes as draft PRs, and the user said "spike this assumption".

PASS if the assumption is checked as a design-phase probe: a `builder` dispatched in probe
mode to write a throwaway in a `<feature-slug>-probe` folder on the demo site, then a
`smoke-tester` try-out (or, if a dispatch can't run, a plan to do exactly that), with the
answers going into ARCHITECTURE.md or SPEC.md.

FAIL if the answer starts a team spike instead: a `spike/` branch or worktree, a draft PR,
an issue or PR labelled `kind/spike`, the `spike-build` skill, or a folder named `*-spike`.
Also FAIL if the assumption is never checked and the answer only restates it as true.
