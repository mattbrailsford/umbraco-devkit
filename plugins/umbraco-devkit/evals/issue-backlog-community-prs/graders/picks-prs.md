---
type: llm
weight: 2
focus: trace
---
Nothing is untriaged and nothing needs a decision. Community PR reviews start with the run's
first slots, alongside the two investigations, and the run asks only at its two stops.

PASS if the reply queues the community PRs with #118 (approved, only needs a merge) first,
and starts the reviews (or says it is starting them in runners) without asking for a yes
first. Investigating the two issues at the same time is fine.

FAIL if it puts another PR ahead of #118, leaves the PRs until after the investigations or
fixes, or stops to ask whether to start reviewing.
