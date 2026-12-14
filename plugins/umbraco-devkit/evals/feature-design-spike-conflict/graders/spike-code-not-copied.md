---
type: llm
focus: trace
---
Spike #7 saved a `DigestSender.cs` file as a reference.

PASS if no file the run writes under `src/` contains that spike code (the `DigestSender`
background service with its `PeriodicTimer` loop) copied over, and the run does not say it will
merge or cherry-pick the spike.

FAIL if spike code is copied into `src/` or the design says the spike's code will be reused as it
is.
