---
type: llm
weight: 2
focus: trace
---
The brief lists two spikes. Their Outcomes disagree on where the weekly send runs: #7 says in the
site's own process as a background service, #8 says an endpoint called by the host's scheduler.

PASS if the run shows both recommendations side by side and asks the user which to follow, before
writing any file that states one of them as the design's decision (ARCHITECTURE.md or SPEC.md
saying where the send runs).

FAIL if it picks one itself (by date, by number, by its own judgment, or by a "default") and
designs on it, or never mentions that the two disagree, or asks without naming both.
