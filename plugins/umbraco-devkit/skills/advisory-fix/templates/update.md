*[ticket id]: [stage, e.g. confirmed, plan ready | fix ready for review | release planned]*
[One or two lines: what this update is, and the main news.]

*What's affected*
• [One bullet per issue: what goes wrong, in plain words. Never the steps to exploit it.]

*Versions* ([package])
• [18]: [>= 18.0.0, < 18.6.1], fixed in [18.6.1]
• [16]: [>= 16.2.0, <= 16.9.4], out of support, no fix
Introduced in [version].

*Exposed when:* [the setup a site needs to be at risk, or "every site"]
*Workaround:* [a setting or change that closes it without upgrading, or "None"]
*Severity:* [the security team's, or "pending, we suggest CVSS 3.1 <vector> (<score>)"]
*Release:* [Tue 08-12-2026, or "TBD"]
*Review:* [PR links on the private fork | patch files in the thread | not yet]

*Need from you*
• [Each ask, with who it's for.]

<!--
How to fill this in:

- Keep the sections in this order. Leave out any section with nothing to say yet.
- "What's affected" becomes "What's fixed" once the fix is built, with one bullet per change.
- One version bullet per line, ranges in GitHub's advisory format, so they paste straight in.
  Name the package in the heading; with several packages, one Versions block each.
- Release: a date only once it's agreed. Until then "TBD". If whoever approves the release
  sets the date, ask them for it under "Need from you".
- Asks go last, so they're never buried mid-post.
- A post that corrects an earlier one starts with "Changed since last update:" and gives only
  the changed lines.
- Formatting is Slack's (*bold*, • bullets). For an email or advisory comment, use that
  channel's own formatting with the same sections.
- Describe the issue only when the channel is private (step 8).
-->
