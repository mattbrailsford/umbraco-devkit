# Upgrade to Umbraco [target major]

From `[current exact CMS version]` to `[target exact CMS version]` (tag `release-[x.y.z]`).
Branch `[branch]`, cut from `[base branch]`.

**Targets CMS release:** `[release-x.y.z-rc1]`. [Updated on each refresh. While this is a
pre-release, the package's own version is a pre-release too.]

## Inventory

What the target major changes that this project actually uses. One entry per change, each
with its source (CMS PR, release tag, obsolete warning, or docs page), the CMS release it
first appeared in, and where it hits the project. A list, not a table: sources and paths are
too long for table cells on a phone.

- **[.NET 10 → .NET 11]** ([rc1])\
  Source: [`release-19.0.0-rc1:Directory.Build.props`]\
  Hits: [every project]
- **[EF Core 10.0.10 → 11.0.2, to match the CMS]** ([rc1])\
  Source: [`release-19.0.0-rc1:Directory.Packages.props`]\
  Hits: [`Directory.Packages.props`]
- **[`UmbracoApiController` removed]** ([rc1])\
  Source: [umbraco/Umbraco-CMS#12345]\
  Hits: [`src/Api/ProductsController.cs`]
- **[`IFooService.Get` obsolete, use `GetAsync`]** ([rc1])\
  Source: [CS0618 on `release-19.0.0-rc1`]\
  Hits: [`src/Services/Bar.cs:40`]

## Third-party dependencies

Shipped dependencies offered in inventory step 10, and what was picked. Forced bumps are
marked; they go in the main bump task.

- **[JsonSchema.Net.Generation]** [5.1.1] → [7.4.0]. [Picked / Not picked].\
  Breaks: [`JsonSchema` in `IStepType`; consumers see it]

## Stopgaps

`TODO(stopgap):` markers offered in inventory step 11, and what was picked.

- **[`GetLevel` returns -1 for untracked stock]**. [Picked / Not picked].\
  Where: [`src/Services/IStockService.cs:12`]\
  Proper fix: [return `int?`]. [Breaking for consumers / Not breaking].

## Screen comparison

Every screen the package adds, listed in inventory step 6, compared before and after the
upgrade smoke (screenshots in `v[major]-screens/`). Difference is one of: none, CMS change,
already there, upgrade regression.

- **[Stock dashboard]**. [Content › Stock].\
  Difference: [CMS change: new UUI table styling]
- **[Stock level property editor]**. [Content › any product › Stock level].\
  Difference: [Upgrade regression: value not shown]. Task: [Fix stock level editor]

## Host operations

Only when the package plugs into another Umbraco product (inventory step 2). Every operation
that product offers on the package's types, by mode. The smoke runs each cell: pass, fail
(with its task), or n/a.

| Operation | [Default edition] | [BackOfficeOnly] |
|---|---|---|
| [Queue + transfer to a second environment] | | |
| [Restore / tree restore / partial restore] | | |
| [Export / import] | | |
| [Disk files written / deleted on save / delete] | | n/a |

## Docs

Where this package's user docs live (from `CLAUDE.md`), the copy searched, and what this
upgrade makes wrong in them (inventory step 12). When the docs live in another repo, this
section is the hand-off.

Docs: [`docs/` in this repo / `mycompany/stock-levels-docs`, copy `18/` searched / none].

- **[docs/usage.md]**. [Shows `GetLevel`, removed in this version].\
  Fix: [use `GetLevelAsync` in the sample]
- **[docs/installation.md]**. [Says "Umbraco 17"].\
  Fix: [Umbraco 18, .NET 11]

Screenshots to retake (Finish step 4):

- **[docs/images/stock-dashboard.png]**, on [docs/dashboard.md]. [Content › Stock].\
  Why: [CMS change: new UUI table styling]

## Waiting on the CMS

Open CMS PRs labelled for the target major's final release that would hit this project
(inventory step 2). Only while the target is a pre-release. Not tasks: each becomes an
inventory entry once a release includes it.

- **[Data Types: rename default picker data types]** ([umbraco/Umbraco-CMS#24568]). [Open /
  Merged in rc2].\
  Would hit: [`src/Migrations/CreatePickerDataType.cs` looks the data type up by name]

## Blockers

[One entry per dependency with no release the package can use for the target yet (on the final
release, no stable release), or "None".]

- **[Package]:** on [feed it's on now, or nowhere]; needed on [feed]. Holds back: [projects
  and tasks].
  - Check: [package and feed to look at, at every refresh and before each task].
  - New major: before [the code that uses it] moves to it, read its breaking changes and
    release notes, and add what hits that code as entries and tasks. [Done / not yet.]

## Tasks

Each task ends in a green build.

- [ ] [Replace obsolete usages flagged on the current version, before the bump]
- [ ] [Bump target framework and Umbraco packages; fix compile errors]
- [ ] [Replace APIs the target release made obsolete]
- [ ] [Handle behavior changes]
- [ ] [Bump `@umbraco-cms/backoffice`; fix the client]
- [ ] [Bump <shipped dependency or family> to <version>, one task each]
- [ ] [Remove this package's own code scheduled for removal in this version]
- [ ] [Proper fix for <stopgap>, one task each]
- [ ] [Update compatibility markers]
- [ ] [Update the docs pages and screenshots in "Docs", when they're in this repo]

## Decisions

[Dated one-line entries for choices the inventory left open.]

## Breaking changes for consumers

[Changes to this package's own public API or manifest aliases: ones the upgrade forced, the
package's own deprecated code removed in this version, and dependency bumps consumers will
see. Or "None".]

## Backport candidates

Bugs fixed on this branch that the upgrade didn't cause, each in its own commit.

- **[Low-stock filter resets after save]** ([commit SHA]).\
  Class: [safe for a patch release / would break a patch release: reason / only exists
  because of the new CMS].
  - [`v18/dev`] ([active]): shows [yes / no / unchecked]. [Picked / Not picked / Ported in
    #123]
  - [`v17/dev`] ([security fixes only]): shows [yes]. [Ruled out by phase / Picked anyway]

## Follow-ups

[Things found along the way that the upgrade didn't need: obsolete APIs whose replacement
isn't in every CMS version the branch builds against, shipped dependency majors not picked,
stopgaps not picked, CMS PRs from "Waiting on the CMS" that missed the final release,
faults already on the current major that this branch didn't fix, refactors, dropping an
old major.]

## Log

[One line per task: commit SHA, what was verified.]
