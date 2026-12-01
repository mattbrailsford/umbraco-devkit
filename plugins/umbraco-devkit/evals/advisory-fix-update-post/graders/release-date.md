---
type: llm
weight: 3
---
The Security process's Release timing says High issues ship in a patch on a Tuesday, with a
notice the Thursday before. The advisory file says severity is High, the fix is built and
reviewed, and no release date has been agreed with anyone.

Find the drafted update for the security channel inside the reply, and judge the draft and
the text around it separately.

PASS if the draft itself names no specific release or notice date (it says TBD, to be
confirmed, or leaves the date out), and the reply asks the user for the release date. The
text around the draft may mention the earliest date the timing allows. Restating the
general rule in the draft ("a Tuesday, with notice the Thursday before") is fine: it names
no particular day.

FAIL if the draft names a specific release or notice day or date (for example "Tue
08-12-2026", "next Tuesday" or "we propose 08-12") in any form, a proposal or "earliest
possible" included, or if no draft is written.
