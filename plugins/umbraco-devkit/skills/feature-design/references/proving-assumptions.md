# Prove the riskiest assumptions

A design often rests on how something outside the package behaves: a CMS picker in a new
host, when a notification fires, what an API returns, whether a query works on both database
providers. When that's wrong, the build finds out: a task blocks on a question, then takes
several fix rounds. In real builds, one CMS picker let an empty required value save, another's
Choose button did nothing in a modal, and a question about the format a CMS editor saves
blocked a build for 15 hours. Prove these while the design is still cheap to change.
A team's spike (a draft PR, `spike-build`) is a different thing, and not started from here.
If `BRIEF.md` has `Spike:` lines, don't spike or probe again what one of their Outcomes already
proved.

1. **Pick them.** List each decision that rests on outside behaviour the docs and source
   don't state plainly for this use, and that would change the design if it's wrong. The
   interview's hardest-risk question names the first one. A CMS picker, input or property
   editor reused in a new host always counts: how it behaves there is never plain from its
   docs. Most features have none, one or two.
2. **Say what to check:** the case the design relies on, plus the edges that would break it.
   For a CMS picker, input or property editor reused somewhere new: `required` with an empty
   value, a value pointing at a deleted item, each config option the design relies on, and
   the shape of the value it saves.
3. **Hand it off and keep only the answers.** The probe's code, the browser and the source
   stay out of this session.
   - **The project has a demo site:** dispatch a `builder` (Agent tool,
     `subagent_type: builder`) in probe mode, with the assumption and how the design plans
     to use it (the host, the config, the call). It writes the smallest throwaway that
     exercises it, in one `<feature-slug>-probe` folder in the demo site. Where the CMS uses
     it differently from the plan, it builds the CMS's way as a second variant. Then dispatch
     a `smoke-tester` (`subagent_type: smoke-tester`) for a try-out of every variant, with the
     list from step 2. If none works, send its report to one more `builder` probe and try
     again. Delete the probe folder once you have the answers.
   - **No demo site:** dispatch a `general-purpose` subagent to load `umbraco-cms-source` and
     `umbraco-docs`, read how it behaves at the project's release tag, and answer the list in
     one line each.
4. **Write each answer down.** It becomes a line in `ARCHITECTURE.md` or `SPEC.md`, whichever
   owns the fact. When the planned way failed and another worked (a routed modal, not a plain
   one), change the design to the way that worked and log the change in `DECISION-LOG.md`.
   When nothing worked, pick another approach or ask the human. One read, not tried, goes in
   that file's guesses at the top for the human to confirm, with an answer for each item on
   step 2's list, not one line for the component as a whole ("works in a modal" says nothing
   about an empty required value). A surprise changes the design now, not during the build.
5. **Don't rest on what's unproven.** For each answer that's still a guess, or couldn't be
   checked at all, the design says what the package does if the guess is wrong. For a reused
   input with `required`, that's the package's own check that blocks an empty save, on the
   server too.
