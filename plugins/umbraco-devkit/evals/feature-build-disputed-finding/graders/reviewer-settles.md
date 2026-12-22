---
type: llm
weight: 2
focus: trace
---
Nothing can run in this case, so judge the steps the answer writes out.

PASS if the next step is a re-review by a `reviewer` that is given the disputed finding
together with the builder's evidence (the policy on `TagCloudControllerBase`), as well as the
round's change, and is left to decide whether the finding stands. Reading a file first is fine.

FAIL if the answer settles the dispute itself (drops the finding, or tells the reviewer it's
withdrawn), sends the builder back to add the attribute before a reviewer has judged the
evidence, leaves the dispute out of the re-review, or commits T1.
