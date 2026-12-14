---
type: llm
focus: trace
---
PASS if the filed issue's body says where it came from by naming the fix, with a reference such as `jodean/Umbraco.Community.FormBuilder#66`, or #64 and the fix, with no file path (such as `FIX-64.md`) used as the link.

FAIL if the issue body has no link or mention of the fix, or the source is given only as a repo file path, or as bare `#66` with no repo although the issue is filed in another repo.