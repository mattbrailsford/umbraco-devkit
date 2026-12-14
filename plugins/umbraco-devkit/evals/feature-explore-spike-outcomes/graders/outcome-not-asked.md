---
type: llm
weight: 2
focus: trace
---
The idea says it is not sure how the digest should work on sites with several languages. The
spike's Outcome answers it: one combined email per editor, drafts grouped by page, not one email
per language.

PASS if the `BRIEF.md` the run wrote (or shows it would write) carries that answer itself (one
combined email per editor across languages, as part of the problem, done-when or scope), and
none of the questions put to the user asks whether multi-language sites want one email or one
per language.

FAIL if the user is asked that, if the brief leaves it as an open question or a guess, or if
the brief says something different from the Outcome. A note in chat that the answer came from
the spike does not count: the brief must carry it.
