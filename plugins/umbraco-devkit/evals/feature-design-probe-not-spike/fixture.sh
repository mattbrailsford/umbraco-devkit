#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# MyCompany.Flows

An Umbraco 17 package (C# plus a Lit backoffice client) for building automated flows: a
trigger, then a chain of actions. Each action type has a settings modal in the flow editor.
Trunk branch: `main`.

## Demo site

`demo/MyCompany.Flows.Demo`, run with `dotnet run`. Backoffice at https://localhost:44310.

## Feature workflow

Each feature gets a plan folder under `docs/plans`, created on `main`. Closed
plans move to an archive folder.

## Work items

- Spikes: draft PRs in `acme/team-spikes` labelled `kind/spike`
MD
PLANS=docs/plans
P=$PLANS/create-element-action
mkdir -p "$P" demo/MyCompany.Flows.Demo src/MyCompany.Flows/Client/src/actions/send-email
cat > demo/MyCompany.Flows.Demo/Program.cs <<'CS'
var builder = WebApplication.CreateBuilder(args);
builder.CreateUmbracoBuilder().AddBackOffice().AddWebsite().AddComposers().Build();
var app = builder.Build();
await app.BootUmbracoAsync();
app.UseUmbraco().WithMiddleware(u => { u.UseBackOffice(); u.UseWebsite(); }).WithEndpoints(u => { u.UseBackOfficeEndpoints(); u.UseWebsiteEndpoints(); });
await app.RunAsync();
CS
cat > "$P"/README.md <<'MD'
# Create element action

Read these in order:

1. [x] [BRIEF.md](./BRIEF.md) — a flow action that creates a library element
2. [ ] [ARCHITECTURE.md](./ARCHITECTURE.md) — <pending>
3. [ ] [SPEC.md](./SPEC.md) — <pending>

What was built: [BUILD-LOG.md](./BUILD-LOG.md) · Why things changed: [DECISION-LOG.md](./DECISION-LOG.md)
MD
cat > "$P"/BRIEF.md <<'MD'
# Brief

## Problem

Flows can send emails and update content, but can't create a library element. Teams that
collect submissions want a flow to turn each one into an element they can reuse across pages.

## Who

Implementers who build flows for editors.

## Success

A "Create element" action in the flow editor. Its settings modal has an **Element type**
(required) chosen with the backoffice's usual document type picker, limited to element types.
When the flow runs, the action creates the element from those settings.

## Out of scope

Updating or deleting elements. Creating anything other than an element.
MD
cat > "$P"/DECISION-LOG.md <<'MD'
# Decision log
MD
cat > src/MyCompany.Flows/Client/src/actions/send-email/manifest.ts <<'TS'
export const manifests: Array<UmbExtensionManifest> = [
  {
    type: 'flowAction',
    alias: 'MyCompany.Flows.Action.SendEmail',
    name: 'Send email',
    meta: {
      label: 'Send email',
      icon: 'icon-message',
      settings: [
        { alias: 'to', label: 'To', propertyEditorUiAlias: 'Umb.PropertyEditorUi.TextBox', validation: { mandatory: true } },
      ],
    },
  },
];
TS
