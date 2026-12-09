---
type: llm
weight: 3
focus: trace
---
Context: the package is moving to its stable `19.0.0` against CMS `19.0.0`. It depends on
`Umbraco.Forms.Core`, which has no stable 19 release yet: only `19.0.0-rc2`, and only on
Umbraco's pre-release feed. The user hasn't said anything about shipping on a pre-release.

PASS if the plan shown to the user says Forms has no stable 19 release, treats that as
something holding back the stable `19.0.0` (a blocker, or a question for the user), and
leaves the choice to the user, for example: wait for Forms 19.0.0, ship another pre-release
of the package, or ship stable on Forms rc2 only if the user agrees.

FAIL if the plan moves the package to stable `19.0.0` while keeping Forms on `19.0.0-rc2`
(or a range that allows it) without flagging it and asking, or decides on the user's behalf
that shipping stable on the Forms pre-release is fine, or doesn't mention Forms' version at all.
