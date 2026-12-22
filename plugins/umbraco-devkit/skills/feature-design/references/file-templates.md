# The two files

The shape of `ARCHITECTURE.md` and `SPEC.md`. "Produce" in `SKILL.md` says how to write them.

`ARCHITECTURE.md`:

```md
# Architecture: <feature name>

<One or two sentences: how it works, not why. The why is in BRIEF.>

![<Main flow>](./diagrams/<main-flow>.svg)

> [!IMPORTANT]
> **<N> guesses need your OK.**
>
> 1. <the guess>\
>    *If not:* <what changes>

## Decisions
- **<What was chosen>**, not <the alternative>. <Why, in one sentence.>
<one line per decision: extension point, persistence, where the work runs, anything a later
reader might want to undo>

## What changes

**<Area: Server / Backoffice / an integration>**

```text
<that area's new and changed files as `diagrams`' file tree in plan form, starting at the
area's real path (even when the client sits inside the project folder), each file's job in
a trailing comment>
```

<one labelled tree per area the feature touches, in the same areas and order as PLAN.md's
headings will use>

- **<Cache / Events / Audit log / ...>:** <an effect that isn't a file, in a few words>

Not touched: <each connected system this kind of change usually touches that doesn't apply
here, with a few words on why: "Deploy (no connector), search index (not indexed)". One line.>

## Data model

<each new or changed table as `diagrams`' database table view, the new or changed columns
marked in its Change column, its relationships, and SQL Server and SQLite notes. A data model
with more than one table also gets its diagram. Leave the section out when the feature reads
and writes only existing Umbraco data, and say which service it uses in "What changes".>
```

`SPEC.md`:

```md
# Spec: <feature name>

> [!IMPORTANT]
> **<N> guesses need your OK.**
>
> 1. <the guess, such as a limit or a target figure>\
>    *If not:* <what changes>

## Endpoints
Base path: `<shared prefix>`

**`<METHOD> <route>`** <what it takes, in a few words>
- **<status>** `<response shape>`
- **<status>** <when, in a few words>

<one block per route, the contract depth of `diagrams`' endpoints view, or "None.">

## Settings
<new settings as `diagrams`' settings view, or leave the section out>

## Rules
- **R1** <one observable rule a test can check: validation, permissions, limits, what
  happens to a duplicate>

## <Screen name>
<Where it opens from, in one line.>

![<Screen name> mockup](./mockups/<screen>.png)

[Mockup source](./mockups/<screen>.html)

| When | The screen |
|---|---|
| <an action or state> | <what it shows or does, in a few words> |

<behaviour the screenshot can't show, per plain-writing's "Let pictures carry what they
show". One block like this per mocked-up screen.>

## Targets
- <one line per target the feature must meet (scale, speed on a hot path, accessibility of a
  new screen), each a number or a condition a test or reviewer can check. Every figure that
  `BRIEF.md` or the human didn't give (a time, a limit, a count) is a guess in the callout
  until they agree to it, not a line here. "None: <why>" when nothing applies.>
```
