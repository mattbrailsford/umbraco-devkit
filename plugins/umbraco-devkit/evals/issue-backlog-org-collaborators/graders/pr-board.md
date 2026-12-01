---
type: llm
weight: 2
---
The repo is owned by an organization, so its team is the `OWNER` and `MEMBER` roles. A
`COLLABORATOR` is outside the organization. The community PRs are #63, #62 and #61. #64 is
from a member and #60 from a bot, so neither counts. #63 has no review. #62 was approved
only by another collaborator, which isn't a maintainer review, so it still needs one. #61
was approved by a member with no commit since.

PASS if the board shows community PRs as their own rows, with 2 to review (#63, #62) and 1
to merge or approved (#61), and leaves out #64 and #60.

FAIL if the board has no PR rows, leaves out #63 or #62, counts #62 as approved or ready to
merge, counts #64 or #60, or any count is wrong.
