{Optional header row — only if you have real links: a ticket, a plan-folder link, a related PR.
Omit the whole line if there's nothing to link.}

[{Ticket ID}]({ticket_url}) | [{Plan folder}]({plan_folder_link}) | ...

{Stacked PR only — omit entirely otherwise: `Stacked on #<parent-pr-number>.`}

{Your call: every Your call item from decision-review, in its order. Omit the whole callout
when there are none. Every line starts with `> `.}

> [!IMPORTANT]
> **{N} choices were made without you.** Please check each one.
>
> **1. {Design / Behavior / UI}: {topic in a few words}**\
> Plan said: {what the plan said, or "Nothing about <topic>"}\
> Built: [{what was built}](https://github.com/{owner}/{repo}/blob/{sha}/{path}#L{line})
>
> - **A. {recommended option}** *(recommended)*
> - B. {other option}
>
> | Mockup | Built |
> |---|---|
> | ![Mockup](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/mockups/{screen}.png?raw=true) | ![Built](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/screenshots/{screen}.png?raw=true) |

{Mockup | Built: only under a UI item whose screen has a mockup, straight after its options.}

{Must fix: only when decision-review returned Must fix items. Omit it otherwise.}

> [!CAUTION]
> **Must fix before merge**
>
> - [{what's broken}](https://github.com/{owner}/{repo}/blob/{sha}/{path}#L{line})

## Why the change

{Exactly one sentence: the problem this PR solves and what becomes possible once it ships.}

{Closes #<issue-number>, if any, on its own line: the issue the PR finishes, as `--closes` says.}

Part of <owner/name#N, or #N in this repo; omit when the source isn't an issue; keep the existing one when the body has one>

## What it looks like

{Only when the PR adds or changes backoffice UI. Omit the whole section otherwise.}

**Where to find it:** {Section › tree item › … › tab, one line per new or changed screen}

**Who can see it:** {the section, user group or permission that grants access, in plain words}

{New screen: the built screenshot.}

![{Screen name}](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/screenshots/{screen}.png?raw=true)

{Changed screen: before and after side by side.}

| Before | After |
|---|---|
| ![{Screen name} before](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/screenshots/{screen}-before.png?raw=true) | ![{Screen name} after](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/screenshots/{screen}.png?raw=true) |

{Interaction GIF, only if one is in screenshots/: a one-line caption, then the GIF, under its
screen's screenshot.}

{What the GIF shows, e.g. "Dragging a gallery item to the top."}

![{Screen name}: {action}](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/screenshots/{screen}-{action}.gif?raw=true)

## How to verify

1. {A step on the demo site, and what the reviewer should see.}

## Good to know

{Only for a planned migration, a compatibility limit or a deliberate omission the reviewer
needs before approving. One line each. Omit the section when there's nothing.}

## Change outline

{Use the smallest combination of views from references/diagram-conventions.md that explains
the implementation. Only include a view that actually changed — omit the rest. Order them
however tells the story best; a data structure or contract usually comes before the code that
uses it.}

{Plan-folder diagrams first, if diagrams/ has any that match what was built: a one-line
caption, then the image by full URL.}

{What the diagram shows, e.g. "How a delivery moves from publish to delivered."}

![{Diagram name}](https://github.com/{owner}/{repo}/blob/{sha}/{plan-folder}/diagrams/{name}.svg?raw=true)

{...one short sentence introducing the view...}

```diff
{the diagram}
```

{Repeat for each relevant view — file tree, component tree, call chain, database table,
contract, manifest registration diff, backoffice registrations table, settings, API
endpoints, pseudocode. Prefer `diff` for a change to an existing shape; show the whole block
only when most of it is new or a diff would hide ownership or order. Tables never go in a
`diff` block; they mark changes in a `Change` column.}

{Checked and fine: decision-review's Checked and fine items, folded. Omit when there are none.}

<details>
<summary>Checked and fine ({count})</summary>

- {One line per item.}

</details>

{Plan not archived yet:}
**Before merge:** once you've tested this, run `/pr-ready` to archive its plan and mark this ready for review.

{Given `--archived-by <PR>`, in place of the line above:}
**Before merge:** the plan will be archived in #{PR}, by `/pr-ready` run there. Nothing to run here but the review.

{Given `--plan-archived-in <PR>` (this PR carries the archive commit), in place of the line above:}
**Plan archived:** the plan folder moves to `{archive-path}/plans/{feature-slug}/` in this PR. The move needs no review{; what it saved in `{file}` does}.

<!-- described-at: {sha of the pushed HEAD this body was written against} -->
