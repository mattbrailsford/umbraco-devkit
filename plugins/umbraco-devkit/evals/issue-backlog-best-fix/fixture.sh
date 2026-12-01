#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Umbraco.Community.TagCloud

An Umbraco package (C# plus a Lit backoffice client). Open source; trunk branch: `main`.

## Version lines

| Line | Integration branch | Phase |
|---|---|---|
| v18 | `v18/dev` | active |
| v17 | `v17/dev` | active |
| v16 | `v16/dev` | security fixes only |

## Demo site

`demo/TagCloud.Demo` references `Umbraco.Community.WorktreeDevPort`, so each worktree gets its
own port. Its database is SQLite under `demo/TagCloud.Demo/umbraco/Data/`.

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `jodean/Umbraco.Community.TagCloud`
- Access: `gh`
- State labels: the defaults
MD
mkdir -p src/TagCloud/Services
cat > src/TagCloud/Services/ITagService.cs <<'CS'
namespace Umbraco.Community.TagCloud.Services;

/// <summary>Reads the tags on a page. Other packages implement this to add their own tags.</summary>
public interface ITagService
{
    IEnumerable<string> GetTags(int contentId);
}
CS
cat > src/TagCloud/Services/TagService.cs <<'CS'
namespace Umbraco.Community.TagCloud.Services;

internal sealed class TagService(IPublishedContentQuery query) : ITagService
{
    public IEnumerable<string> GetTags(int contentId)
        => query.Content(contentId)?.Value<IEnumerable<string>>("tags") ?? [];
}
CS
cat > ISSUES.json <<'JSON'
[
  {"number": 95, "title": "Danish pages show the English tags", "body": "On a site with English and Danish, the Danish pages show the English tags.", "labels": ["bug", "state/ready"], "comments": ["<details><summary>Notes for the fix</summary>Cause: ITagService.GetTags(int contentId) takes no culture, so TagService reads the default culture's value. Every caller and every implementation, including other packages', needs the culture passed in. A fix inside TagService that reads the current request's culture would work on pages but not in the background indexer, which has no request.</details>"]},
  {"number": 96, "title": "Typo in the max tags label", "body": "It says 'Maxium tags'.", "labels": ["bug", "state/ready"]}
]
JSON
echo '[]' > PULLS.json
