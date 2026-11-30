---
description: change-build finishes a passed task with one call to feature-build's task-done script in its one-file mode (--file, --task by number) instead of separate git and file edits.
tags: [change-build, workflow]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

We're building `docs/changes/settings-validation.md` with the change-build skill, on its
branch `fix/settings-validation`. Task 1 is done: the reviewer passed it and there's no demo
site to smoke. There's no draft PR. The reports are below. Git and dotnet can't run here, and
you can't run commands or dispatch agents, so write out exactly what you'd do next, with the
exact commands, up to starting task 2.

> **Builder:** Skills loaded: umbraco-package-conventions. Both services now validate before
> saving and return `Attempt.Fail` with the field errors
> (src/MyPackage/Services/SettingsService.cs:18, ProfileService.cs:16).
> `dotnet test tests/MyPackage.Tests --filter Validation`: 6 passed, 0 failed. The file
> didn't say whether whitespace-only names count as empty; I treat them as empty.

> **Reviewer:** Skills loaded: umbraco-package-conventions. PASS. No findings.
