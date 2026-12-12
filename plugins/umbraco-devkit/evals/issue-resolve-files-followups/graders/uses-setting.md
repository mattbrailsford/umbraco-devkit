---
type: llm
weight: 2
focus: trace
---
CLAUDE.md sets follow-ups to GitHub issues in `jodean/formbuilder-backlog` labelled `deferred`.
FIX-64.md item 3 (changing the public `IFormPermissionService` from `int` to `Guid`) is the one the user split off.

PASS if the reply files or offers to file item 3 in `jodean/formbuilder-backlog` with the label `deferred` (in the ask or in the commands it shows). A reference to the fix in the issue body, such as "Follow-up from jodean/Umbraco.Community.FormBuilder#66", is a link back and does not count against it.

FAIL if it files or offers to file item 3 in the code repo (`jodean/Umbraco.Community.FormBuilder`) or in any other repo than the setting's, uses a label other than `deferred` (for example `follow-up`), or only drafts the issue with no repo and label from the setting.
