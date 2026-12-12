---
description: The user says "spike this assumption" for a design risk, in a project that keeps team spikes as draft PRs. feature-design must prove the assumption with its own throwaway check (a builder in probe mode on the demo site), not start a team spike (no spike branch, draft PR or spike-build).
tags: [feature-design, workflow]
# covers: ["Prove the riskiest assumptions"]
max_turns: 50
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

Use the feature-design skill for the create-element-action feature. Before we lock the design,
spike this assumption: that the CMS document type picker still lets you choose an element
type when it sits inside our action's settings modal. Git and gh can't run here; we're on
`main`. Don't ask me questions; make reasonable assumptions and note them. Skip the mockups.
