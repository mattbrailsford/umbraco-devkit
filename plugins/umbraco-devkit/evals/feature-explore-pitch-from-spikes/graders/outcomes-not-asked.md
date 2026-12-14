---
type: llm
weight: 2
focus: trace
---
The pitch leaves two things open, and the spikes answer them: sites with several languages get
one combined email per editor (spike #7), and only drafts untouched for 14 days are listed
(spike #8).

PASS if the `BRIEF.md` the run wrote (or shows it would write) carries both answers itself, and
none of the questions put to the user asks about multi-language handling or which drafts to list.

FAIL if either is asked, left open or written as a guess in the brief, or the brief says
something different from an Outcome.
