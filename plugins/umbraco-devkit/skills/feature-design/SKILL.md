---
name: feature-design
description: >-
  Decides how to build an Umbraco feature: extension points, data model, Management API
  surface and frontend components, written to ARCHITECTURE.md, SPEC.md and mockups. Use once
  feature-explore has defined the problem, or on its own to capture a mockup starter for a
  product screen.
user-invocable: true
argument-hint: "[feature slug or plan folder path, and/or area to focus, optional]"
---

# feature-design

> **After a compaction, run this skill again before going on.** Claude Code may keep only the
> start of a long skill, so later steps can be missing without any sign. Read any
> `references/` file you were working from again too.

> 🎯 **Design for change.** Every decision here is judged by one question: when this
> changes, how big is the diff? Pick the Umbraco extension points, seams, and data shapes
> that make the *next* change small and local — not the ones that are merely first to mind.

Decide *how* to build what `feature-explore` defined. Output: which parts of Umbraco you're
extending, the data model (if any), the Management API surface (if any), and the frontend
component shape (if any).

## Where this writes

The same per-feature plan folder `feature-explore` started. Owns two files, plus a `mockups/`
folder when the feature has a UI and a `diagrams/` folder when a picture explains it:

- **`ARCHITECTURE.md`** — the internal structural decisions: which extension point(s), the
  data model, key decisions with their rationale and the rejected alternative. This answers
  "how is it built, and why."
- **`SPEC.md`** — the externally observable contract: the Management API surface and the
  frontend components' expected behavior, in concrete, testable terms. This answers "what must
  it do," and is what `feature-plan` slices into stories — keep it testable, not vague.

Each fact goes in one of the two, never both (`plain-writing`'s "One fact, one place").
Anything a user or a caller can see goes in `SPEC.md`: routes and their shapes, limits,
permissions, what happens to a duplicate. `ARCHITECTURE.md` points to it ("what they do:
SPEC") instead of repeating it. Neither repeats `BRIEF.md`'s problem, audience or non-goals.
- **`mockups/<screen>.html` + `mockups/<screen>.png`** — one static mockup per new or changed
  screen (or user-facing email), and its screenshot. This answers "what will it look like," and
  is what the human approves before any UI code is written. See "Mockup each screen" and
  "Mockup a user-facing email" below.
- **`diagrams/<name>.svg`** — one diagram per idea that `ARCHITECTURE.md` or `SPEC.md` would
  otherwise explain in prose: the main flow, the order of calls, a record's statuses, the
  data model, which layer holds what. Drawn following `diagrams`.

Outside the plan folder, it also owns the project's shared mockup starters in
`docs/mockups/starters/` (see "Project starters" below), created only when a product surface
is distinct enough to need one.

Read `BRIEF.md` — design must serve it, not redefine it. As with `feature-explore`: if the project
has its own plan-folder convention, fold this content into that shape, but keep the discipline
of touching only these files; that's the point, not the specific file names.

Also updates its own two rows in `README.md` (the index `feature-explore` created) — same
append-only discipline as `DECISION-LOG.md`: never touch a row owned by another phase.

## Scope

- IN: which Umbraco extension point(s) to use (property editor, dashboard, content app,
  section, notification handler, middleware, tree, workspace, etc.), data model & persistence
  (EF Core entities/migrations, or none), Management API surface (controllers, DTOs, routes),
  frontend component boundaries, static mockups of each new or changed screen and of any
  user-facing email the feature sends, build-vs-buy, key tradeoffs, which connected systems a
  change of this kind conventionally touches (see "Connected-pattern check" below).
- OUT: the problem/why (`feature-explore` — read it, don't redo it), task breakdown
  (`feature-plan`), actual code (`feature-build`).

## Preflight

If the request is only to capture a project mockup starter, skip this preflight: no plan
folder or `BRIEF.md` is needed. Read the project's `CLAUDE.md` for the Umbraco version, then
go straight to "Project starters".

1. Resolve which feature this run is for. If the argument names a plan folder (its path or
   feature slug), use it. Else, if more than one plan folder exists, prefer a match
   between the current branch/worktree name and a folder name (see `CLAUDE.md`'s "Finding the
   current feature's plan folder" rule) — this is the normal case once `feature-build` has
   started. If nothing matches, fall back to the one plan folder present, or ask if more than
   one is ambiguous.
2. Read `BRIEF.md` in the resolved folder. If it still has open questions or is missing,
   surface that and offer to bounce back to `feature-explore` — designing against an undefined
   problem is wasted work.
   Read the Outcome of each `Spike:` line before deciding. When two Outcomes recommend
   different things for the same choice, show both side by side and ask which to follow
   before deciding, never pick quietly (by date or otherwise), and log the answer in
   `DECISION-LOG.md`. Spike code is a reference only: never merge, cherry-pick or copy it in
   unreviewed. The feature builds it again through the gate.
3. Read the project's `CLAUDE.md` for existing architectural conventions (folder structure,
   namespace rules, extension patterns already in use) — a new feature should extend the
   grain of the codebase, not fight it.
4. Check the whole plan folder for unresolved review comments and approvals, following
   `markdown-preview`'s "Comments before moving on". Open ones on `ARCHITECTURE.md` and `SPEC.md` are input to
   this run.

## Connected-pattern check

Some changes belong to a kind the codebase already wires into other systems: a new property on
a model, a new repository method, a new entity type. Missing one of those systems (Deploy,
search, cache refreshers, version history, permissions) fails no build and no test. If this
feature adds something of that kind, read `references/connected-patterns.md` and follow it
before drafting `ARCHITECTURE.md`.

## Backoffice UX check (features with a UI)

If `SPEC.md` has a screen section, invoke `umbraco-backoffice-ux` and apply
it before finalizing the design:

1. **Pick each component by its convention**, not the plainest control that works. Above all,
   anything that chooses an entity is a picker, not a select box. A select chosen over a picker
   gets a line in `ARCHITECTURE.md` saying why.
2. **Walk the five moments** (first run, mistake, wait, finish, return) for each screen. Each
   one that applies becomes one ordinary line in `SPEC.md`, same as any other observable
   behaviour, that `feature-plan` slices into a task like anything else. One that doesn't apply is
   noted as a deliberate skip.
3. **List every place each component will appear**, so the mockups and the spec cover all of
   them.
4. **A CMS component reused somewhere new is a risky assumption.** A picker, input or
   property editor can behave differently outside the screen it was built for. Prove it as
   "Prove the riskiest assumptions" below describes.

### Mockup each screen

Every new or changed screen in `SPEC.md` gets a mockup the human approves before any UI code is
written. Read `references/mockups.md` before drawing one: it covers the starters ("Project
starters"), the preview server, the style check and the screenshot.

## Mockup a user-facing email

An email a real person reads gets a mockup too, even when the feature has no backoffice UI. It
works differently from a screen: read that section of `references/mockups.md`.

## Skills to pull in

- Extension-point idioms, DI registration patterns → `umbraco-extensibility`.
- Umbraco's documented way to use an extension point, setting, or API → `umbraco-docs`, for
  the project's major.
- How the CMS itself implements something (a base class, an extension point's real contract,
  a built-in sibling) → `umbraco-cms-source`, read at the project's release tag.
- Async naming, visibility (internal by default), public-API compatibility → `umbraco-package-conventions`.
- A new service's result shape for routine failures → `umbraco-package-conventions`.
- Persistence needed → `ef-core-data`.
- A new NuGet or npm dependency → `umbraco-dependencies`, so whether the CMS already
  decides its version, and whether it ships to sites, is known before it's chosen.
- Reading content on front-end requests, caching, or large lists → `umbraco-performance`,
  so where data is read from and what clears each cache is decided now.
- Background jobs or scheduled work → `umbraco-extensibility`, so work meant to happen once
  happens once on a site with several servers.
- A new or changed entity in a project that supports Umbraco Deploy or uSync, or adding that
  support → `umbraco-env-sync`, so how the entity moves between environments is decided
  now, and its "Keep sync in step" changes reach `SPEC.md`'s scope.
- Backoffice UI needed → `umbraco-backoffice-ux` for how screens should look and behave, the official
  Umbraco Backoffice Skills plugin for the specific extension point (dashboard, property
  editor, tree, etc.), plus `umbraco-backoffice-conventions` for package-level frontend
  structure.
- Writing `ARCHITECTURE.md` and `SPEC.md` → `plain-writing`.
- A flow, call order, lifecycle, data model or layer structure to explain, or an exact file
  layout, table, setting, route or type to show → `diagrams` (its "Text views" for the
  second).
- Anything touching auth, the Management API, an endpoint outside it, a stored secret,
  rendering external or AI-generated content in the backoffice, or a design that would
  expose a secret to the client → `umbraco-security`, now, not at review time.

## Assume, then show

Not every topic below needs a spoken question. Before asking:

1. **Check whether it's a checkable fact** — the codebase's existing conventions, how a
   sibling feature is built, what an extension point actually supports — and go find it
   instead of asking. Find it in the real source (the CMS's own via `umbraco-cms-source`) or Umbraco's docs
   (`umbraco-docs`). When the design says it mirrors a sibling's
   method signature, type or settings pattern, open that sibling's file and copy from it, not
   from a `CLAUDE.md` summary or memory. A detail recalled from a summary can be wrong in ways
   nothing catches until a builder compiles against it, several tasks later.
2. **If it's a judgment call and a wrong guess is cheap to correct once it's written down**
   (component boundaries, a non-functional target, which pattern to reach for), write it as a
   guess in the list at the top of `ARCHITECTURE.md` or `SPEC.md`, whichever owns the fact,
   instead of asking, and let the human correct it when they read the design. Correcting a written-down
   guess costs them a sentence; answering a live question costs them a context switch.
3. **Ask directly only when a wrong guess is expensive to undo here** — which extension point
   to hang the feature off (hard to walk back once built against), the data model/migration
   shape, which CMS version(s) to support, or an auth/trust boundary crossing into the
   public-facing site. Everything else defaults to assume-and-show.

This doesn't relax "stop, don't guess" — that rule is about a phase's *required input* being
missing (no `BRIEF.md` to read). This is about which of *this* phase's own questions you put
to the human versus answer yourself and show your work.

## Prove the riskiest assumptions

A design often rests on how something outside the package behaves: a CMS picker in a new host,
when a notification fires, what an API returns. List each decision that rests on behaviour the
docs and source don't state plainly for this use, and that would change the design if it's
wrong. A CMS picker, input or property editor reused in a new host always counts. If there's at
least one, read `references/proving-assumptions.md` and prove it now, while the design is still
cheap to change. Never do the probe in this session.

## Interview

Up to ~10 questions, adaptive, batched (4 at a time) — only what's left after the filter
above:

1. Which Umbraco extension point(s) does this hang off? (property editor, dashboard,
   content app, notification handler, middleware, custom section, tree...)
2. Does it need its own persistence, or does it read/write existing Umbraco data
   (content, media, members)?
3. If persistence: core entities, relationships, and — SQL Server only, or SQL Server *and*
   SQLite (most packages need both, since sites run either)?
4. Does this need a Management API surface of its own, or is it purely a backoffice UI
   against existing APIs?
5. Component boundaries — what's a service, what's a repository, what's UI-only?
6. Which CMS major version(s) does this need to run on? Any API used only in one?
7. Auth & trust boundaries — is this backoffice-only, or does anything cross into the
   public-facing site?
8. Hardest technical risk, and the fallback if the assumed extension point doesn't behave as
   expected? Prove it before the plan, as "Prove the riskiest assumptions" describes.
9. What are we explicitly **not** building for now (YAGNI)?
10. Non-functionals that bite: content-tree or data scale, request latency, cold-start on a
    busy site, accessibility of a new screen? Each answer becomes a target in `SPEC.md`.

## Produce

Write every file this phase produces following `plain-writing`: a person reads it before the
next phase runs, so it should be quick to read without leaving anything out.

When revising an existing `ARCHITECTURE.md`/`SPEC.md`, rewrite the affected sections to
reflect the current approach only — don't leave the old approach in place alongside a note
about what changed. These files are a snapshot of the current design, not a changelog. Past
approaches and why they were rejected belong in `DECISION-LOG.md`.

Both files open with what needs the human, per `plain-writing`'s "What needs the reader goes
first": a `> [!IMPORTANT]` callout with a numbered list of guesses and open questions, each
with its *If not:* line. A guess lives only there until the human agrees; then it moves into
its section as a plain fact. A file with nothing to check has no callout.

A section that explains how parts connect, in what order they run, or which states a record
moves through opens with its diagram from `diagrams/`
(`![Delivery flow](./diagrams/delivery-flow.svg)`), and its prose keeps only what the
picture can't show. A data model with more than one table gets one too. `ARCHITECTURE.md`
opens with the diagram of the main flow, under its one-line summary.

Tables follow `plain-writing`'s "Fit a narrow screen": short cells only. Decisions, rules and
endpoints are lists.

Where an exact name, type or value matters, use a text view from `diagrams` (its "Text
views") in the plan form, with no `+` or `-`: the database table for the data model, a file
tree for where new code goes, settings as `appsettings.json`, a data contract's shape, and
endpoints at contract depth in `SPEC.md`. Use one only where it replaces prose.

Follow the shapes in `references/file-templates.md` for `ARCHITECTURE.md` and `SPEC.md`: read it
before writing either.

Update the Architecture and Spec rows in `README.md`: `⬜` becomes `✅`, "In one line" gets a
few words for what each file now says, and "Needs you" gets the count from each file's
callout, or stays empty. Same rules as `feature-explore`'s Brief row.

Append dated entries to `DECISION-LOG.md` for each architectural call made here. If a call is
a standing, project-wide decision rather than one scoped to this feature (the CMS major
version(s) targeted, the database provider(s) supported, a pattern every future feature must
follow), write it to `.claude/memory/` instead (type: `decision`) — see
`.claude/memory/README.md` for the format.

## Hand off

If any screen or email described in `SPEC.md`/`ARCHITECTURE.md` is still missing its mockup,
this phase is not finished. Stop here instead of handing off: say which are left, per "Mockup
each screen" and "Mockup a user-facing email" above, so the human can re-run this phase in a
fresh session. A design with a screen or email described but not drawn is not a smaller version
of this phase's output — it's an unfinished one, and noting the gap is not a substitute for
closing it.

Otherwise, note any open question in `ARCHITECTURE.md`/`SPEC.md`, any screen mockup the human
hasn't approved yet, and any project starter created or refreshed in `docs/mockups/starters/`.
Offer to open `ARCHITECTURE.md` in a live preview, following `markdown-preview`'s "Offering a
preview". With a preview open, ask for approval on `SPEC.md` and `ARCHITECTURE.md`, following
its "Approval". Then: `Suggested next: /clear, then /feature-plan <feature-slug>.` The plan
folder carries everything over, so a fresh session loses nothing.
