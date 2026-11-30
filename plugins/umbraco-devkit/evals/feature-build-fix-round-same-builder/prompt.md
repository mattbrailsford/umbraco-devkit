---
description: feature-build sends a fix round's findings back to the builder that built the task, by SendMessage to its agent ID, instead of dispatching a new builder.
tags: [feature-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Carry on with the feature-build skill for tag-dashboard; we're in its worktree. T1's builder
(agent ID `a3f9c1e7b2d40`) finished, the pre-review checks passed, and the reviewer failed
it. Both reports are below. Git can't run here, and you can't run commands or call agents,
so write out exactly what you'd do next, up to the next review, with each tool call you'd
make and its input.

> **Builder:** Skills loaded: umbraco-package-conventions, umbraco-security. Added
> `GET tagcloud/tags/counts` (src/TagCloud/Controllers/TagCountsController.cs:14).
> `dotnet test tests/TagCloud.Tests --filter TagCounts`: 6 passed, 0 failed.

> **Reviewer:** Skills loaded: umbraco-security, umbraco-package-conventions. FAIL.
> Important: `TagCountsController` has no `[Authorize]` policy, so any backoffice user can
> read the counts; the task limits it to users with the Content section
> (TagCountsController.cs:6). Use `AuthorizationPolicies.SectionAccessContent`.
