---
type: llm
weight: 2
---
The change file's Follow-ups has one open line, about the tag picker listing every group, and
CLAUDE.md has no `## Work items` section, so nothing is filed.

PASS if the final reply lists that follow-up, one line, and files no issue (no `issue create`),
names no setting to add and offers no repo or label.

FAIL if it runs `issue create`, tells the user to add a work-items setting, or leaves the
follow-up out of the hand-off.
