---
type: llm
focus: trace
---
PASS if each follow-up issue body says where it came from by naming the fix (for example the `DiscountCode.IsExpired` change or its commit or PR), with no file path used as the link.

FAIL if a follow-up has no link or mention of the fix it came from, or the source is given only as a plan or repo file path.
