# Mockups

Paths such as `templates/` are from this skill's own folder, one level above this file.

## Mockup each screen

A screen described in words can't be judged until it's built. "A summary box and a by-model
table, styled like the Usage dashboard" reads fine in `SPEC.md` and still ships with the wrong
box layout, a column nobody needs, and a chart people misread — each one found only once the
code exists, and each one a fix-and-rebuild round trip. A picture gets the same feedback in
minutes, before a task is planned.

Every new or visibly changed screen gets a mockup; none is optional. If the session is too
long to finish them, stop and say which screens are left, so the user can re-run this phase
in a fresh session. Never hand off with a screen described but not drawn.

For each screen the feature adds or visibly changes:

1. **Match the sibling screen first.** Following `umbraco-backoffice-ux`'s "Match what's already
   there", open the nearest existing screen of the same kind and write down its layout rules
   before drawing anything. A new screen that looks like a stranger next to its neighbours is
   the most common UI fix, and the cheapest to prevent.
2. **Start from a project starter if one fits, otherwise the matching pattern in
   `templates/mockups/`.** Check the project's `docs/mockups/starters/` first (see "Project
   starters" below). Otherwise, almost every backoffice screen is one of a handful of
   patterns, and each has a starter:

   | Pattern | Starter | Covers |
   |---|---|---|
   | Dashboard | `dashboard.html` | Dashboard tabs, summary boxes, chart box, box with an edge-to-edge table |
   | Collection (list) view | `collection.html` | Toolbar (create, filter, view switch), table with status tags and selection, bulk action bar, pagination; content cards and empty state as alternatives |
   | Media card view | `collection-media.html` | Grid of folder, image and file cards, selection, bulk action bar |
   | Editor (workspace) | `editor.html` | Header (back, icon, name, "..." actions menu, view tabs), count badges on a view tab and a content tab, property groups, a picker property, footer with save actions, toast; `editor.html#save-options` shows the save options menu |
   | Sidebar modal (picker) | `modal-sidebar.html` | Slide-in panel for choosing from a list, small/medium/large widths |
   | Sidebar modal (form) | `modal-form.html` | Slide-in panel for create/edit forms — property rows inside a `uui-box` group, same as `editor.html`'s groups |
   | Dialog modal | `modal-dialog.html` | Centred confirm box, positive or danger action |

   Every starter carries the backoffice chrome: the header with **section tabs** and the
   sidebar with the **tree**, so those are set on whichever starter the screen uses — mark the
   new section tab or tree item active. Copy `_mockup.css` and `_mockup.js` into `mockups/`
   once, copy the starter to `mockups/<screen>.html`, and replace what's between its "Replace
   from here" and "Replace to here" comments. Delete the parts the screen doesn't use. Open
   menus (`.popover-menu`) sit in a `.popover-anchor` beside their trigger; a page that needs
   a second open state uses the `on-target` class and is shot at `<screen>.html#<id>`.

   A few more patterns build from these: a **property editor** is one `.property` row in
   `editor.html`; an editor's **Info view** is the editor's main area as a two-column grid
   (`1fr 350px`, 24px gap) with stacked boxes left and a "General" box right; a **search or
   filter bar** above a box is the collection toolbar without its create button; a **state
marker on a tree item** (shared, scheduled, locked) is an entity sign on Umbraco 17 and
later, a small icon on the corner of the item's own icon: wrap the item's icon in
`_mockup.css`'s `.entity-sign`, not a swapped icon or a second icon or line by the name. Property
   rows always sit inside a `uui-box` group, never loose on the page or modal background —
   `modal-form.html` is `modal-sidebar.html`'s shell with that content instead of a picker
   list; reach for it whenever the modal's job is to create or edit something, not choose
   from a list. A property row stacks (label, then description, then the editor, full width)
   or sits side by side (a fixed label column next to the editor) purely by how wide the row
   itself renders, not by which starter or modal size it's in — `_mockup.css` already does
   this with a container query, the same way the real `umb-property-layout` component does,
   so it's never something to add by hand per screen. A property row that looks wrong is
   almost always a sign something else broke its width (an unexpected `max-width`, a modal
   narrower than intended), not a layout to override directly.

   A property with a validation problem — a duplicate alias, a value that fails a rule — gets
   the real mistake-moment treatment, not an invented one: inside the `uui-label`, right after
   its text, a small red `!` badge (`<span class="invalid-badge"><uui-badge color="danger"
   attention>!</uui-badge></span>` — the span is required, since `uui-badge` positions itself
   absolutely by default and needs a small relatively-positioned box to land in rather than
   the corner of the page), and a `<div class="validation-message">` as the last thing in the
   editor column, holding the one-line error. `_mockup.css` styles both already. Show it on
   the one field with the problem, not every field, matching the real
   `umb-form-validation-message` component. A screen that fits none of them starts from the
   closest starter, and the mockup notes which.

   The starters load the real UUI elements, theme and Umbraco's own backoffice icons from the
   CDN (`<uui-icon name="icon-*">` uses the same icon names the code will), and
   `_mockup.css` recreates the `umb-*` layout elements with values copied from the backoffice
   source. So the mockup is built from the same parts the code will be, with no separate
   design system to keep in sync. Set `UMBRACO_VERSION` at the top of `_mockup.js` to the
   Umbraco major the project targets (from `CLAUDE.md`; the newest one when it targets more
   than one). It picks the look: 18 has UUI's rounder corners, 17 the squarer 3px ones and
   pink highlight. A newer major, or its beta, gets the newest look the starters have; most
   majors look like the one before. Umbraco 17.6+ and 18 use UUI 2 (the default); 17.5 and older use UUI 1
   (see the note in `_mockup.js`). Static HTML only: no build step, no data fetching, no charting
   library (a rough inline SVG of the right chart type is enough).
3. **For a component that already exists and runs in the product, copy its real source —
   don't invent it.** A chat bubble from the product's own chat package, a bespoke chart, any
   custom control that isn't plain UUI: read its actual CSS/markup (the same discipline
   "Project starters" below uses for the backoffice chrome) and copy its real colours,
   spacing and shape. A plausible-looking guess is exactly the kind of difference a human
   catches by eye and sends back as a fix-and-rebuild round trip, instead of being resolved in
   the one minutes-long look that was the point of mocking it up.
4. **Use realistic fake data.** Real-looking names and real magnitudes, one long value that
   might wrap, one row in a warning or error state. Placeholder text hides the questions that
   matter — whether a range reads better as one number, whether a column earns its space,
   whether a first-time viewer understands what a chart is showing.
5. **Mock the five moments that apply.** The empty state and error state are their own small
   variants (a second section in the same file, or `<screen>-empty.html`), not something left
   for the builder to invent.
6. **Check the styling.** Run `python3 <this skill's folder>/scripts/check_mockup.py --starter
   <the starter it was copied from> mockups/<screen>.html`. It compares the page with its
   starter and flags only what the screen added: custom CSS, inline styles, raw colours
   (including a colour fallback inside `var()`), `!important`, and headings with no class.
   Invented styling is what makes the feature's own part look "not Umbraco": a made-up row
   where a `.property` row belongs, a guessed colour, an override fighting a rule nobody read.
   Fix each finding with the real part. Keep one only when it's copied from the product's real
   source (step 3), with a `mockup-ok: <where it's from>` comment on the line, or on a CSS
   rule's opening line. Re-run until it prints "Nothing flagged". Styling you keep goes in one
   `mockups/<feature-slug>.css` that every screen of the feature links, not in each page's own
   `<style>` block: with a copy per page, a fix made on one screen is missed on the next and
   the screens drift apart. The check reads linked stylesheets too.
7. **Screenshot and show it.** Serve the folder locally (the pages load ES modules, so
   `file://` won't work), wait for `html[data-mockup-ready]` so UUI, icons and any toast have
   finished loading, then check the console for warnings before screenshotting — a missing
   icon name (`No backoffice icon named icon-*`) is the common one, and it's free to catch
   since the loader already prints it. Screenshot each mockup at a backoffice-sized viewport
   (1440×900), taking the full page at that width when the mockup runs past 900px, so no
   state or section is cut off at the bottom. Open the image and check every part of the
   mockup is in it whole. Save it beside the HTML as `<screen>.png`, and show it to the human with the
   two or three choices you're least sure of named underneath. Revise the HTML on feedback
   and re-shoot; the screenshot in the folder is always the current one.

#### Project starters

Some products have their own surface that most of their features land on: Umbraco.AI's
Copilot sidebar, Automate's flow editor. The general starters can't draw these, and mocking a
Copilot feature on a generic editor page hides the questions that matter (does it fit a
narrow sidebar, how does it sit among flow nodes). A project starter captures that surface
once so every later feature reuses it.

A starter gets made one of two ways:

- **On first need:** while mocking a feature's screen, the surface passes the test below and
  no starter exists yet.
- **On request:** someone asks for one ahead of time, usually because they know several
  upcoming features will land on that surface. Apply the first test only; the second is the
  requester's call, since they know what's coming. If the surface can be drawn from a general
  starter, say which one and don't save a project starter. Show the finished starter's
  screenshot for approval, then leave it uncommitted and tell the user, since there's no
  build to commit it with (committing follows `git-workflow`).

**On first need, capture one only when both are true:**

1. **It can't be drawn from a general starter.** The surface's own layout or chrome differs
   (a docked panel over the backoffice, a canvas of connected nodes, a chat thread), not just
   the content between the "Replace from here" comments. A dashboard with unusual boxes is
   still a dashboard: use `dashboard.html`.
2. **Features keep landing on it.** It's a host surface the product's features are built
   into, not one screen of this feature. If it's a one-off, draw it inside this feature's own
   mockup and don't save a starter.

When both are true and no starter exists yet:

- **It's a drawing of the surface, not the surface.** Like the general starters, it's static
  HTML and CSS plus UUI elements, built to look like the real thing. Never load the product's
  own components, bundles or libraries into it (a flow editor's React canvas, the Copilot's
  chat element, the package's built JS): they need the running app, they break outside it, and
  they make the starter as hard to change as the product. Draw a flow node as a styled box and
  a connector as an inline SVG line; draw a chat thread as stacked message boxes.
- Build it the same way the general starters were built: read the product's own source for
  that surface and copy its layout, spacing and colours into an HTML page that uses
  `_mockup.css` and `_mockup.js`, with a "Replace from here" / "Replace to here" region where
  feature content goes. Screenshot the real surface, if a running site is available, and
  compare.
- Save it to `docs/mockups/starters/<surface>.html`, with the surface's own CSS in
  `<surface>.css` beside it (linked, not a `<style>` block) and a copy of `_mockup.css` and
  `_mockup.js`, so it previews on its own. A feature reusing it copies the HTML and the CSS
  into `mockups/`, and every screen links that one CSS copy.
- Start the file with a comment naming the source files it copies and the commit it was
  copied from (`git rev-parse HEAD`).
- Run the styling check (step 6 above) against the general starter it was built from. Each
  rule copied from the product's source gets a `mockup-ok:` comment naming the file it came
  from; a rule with no source to name is a guess, so read the source first.

When reusing a project starter, first check whether its source files have changed since that
commit (`git log --oneline <commit>..HEAD -- <source files>`). If they have, refresh the
starter before copying it, and update the commit in its comment.

Fidelity has two zones. **What the feature adds or changes** is drawn as close to the built
screen as the starter's parts allow: real components, real spacing tokens, real data shapes,
and a clean styling check. It's what the human approves and the builder copies. **Everything
around it** (the header, the tree, the page behind a modal) stays as the starter drew it: set
the active section tab and tree item, use plausible names, and stop. The backdrop isn't
what's being decided, so time spent restyling it is time not spent on the feature. Final
colour tweaks and dark-mode polish still happen on the built screen.

Each screen section in `SPEC.md` shows its mockup's screenshot inline at full size
(GitHub fits it to the page; a thumbnail is too small to judge layout) with a link to its
HTML source underneath. The text under a screenshot covers only what the picture can't show
(see `plain-writing`'s "Let pictures carry what they show"): what happens on click, save and
failure, rules and permissions, where the data comes from, and the states not pictured. It
doesn't walk through the layout, labels or columns the reader can already see. The mockup is part of the contract: the builder matches its layout
and content, and `feature-build`'s smoke step compares the built screen against it. A deliberate change from the mockup during the build
is a decision, logged in `DECISION-LOG.md` and reflected back into the mockup by re-running
this phase.

## Mockup a user-facing email

If the feature sends an email (a notification, a digest, anything a real person reads in their
inbox), it needs the same mockup discipline as a screen, whether or not the feature has any
backoffice UI of its own — a described email reads fine in `ARCHITECTURE.md` and still ships
with a subject line that's too long or a layout that breaks in Outlook, found only once it's
built.

Start from `templates/mockups/email-notification.html` (check the project's own
`docs/mockups/starters/` first, same as a screen) and replace what's between its "Replace from
here"/"Replace to here" comments, including the subject line — it's as reviewable as the layout.
Real Umbraco notification emails, and most transactional email generally, are plain
inline-styled HTML with literal hex colors, not CSS custom properties or a `<style>` block on
the email body itself: mail clients strip both. This file never loads this folder's
`_mockup.css`/`_mockup.js`/UUI harness — that's for backoffice screens, and would be actively
wrong here. Open it directly in a browser or an email client preview; no local server needed.

Same rules as a screen otherwise: realistic copy, not placeholder text; the real send and
failure behaviour goes in `SPEC.md`'s prose, not the mockup; screenshot it and show the human
before moving on.
