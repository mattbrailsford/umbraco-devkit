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
mkdir -p .umbraco-devkit/issues
printf '*\n' > .umbraco-devkit/.gitignore
cat > .umbraco-devkit/issues/DRAFTS.md <<'MD'
# Stop 2: PRs to review

## #80
Tags with spaces break the link. Approach: encode tag slugs in the shared link builder.
- v18: #140 (fix/tag-slug-encoding), review PASS, smoke PASS
- v17: #141, port clean, review PASS, smoke PASS
- Choices: none
- Fix landed comment: "Tags with spaces now link to the right page. Thanks for the report! This is expected in an upcoming release."

## #84
Tag counts wrong after unpublishing. Approach: clear the count cache on unpublish.
- v18: #142 (fix/count-cache-unpublish), review PASS, smoke PASS
- v17: #143, port clean, review PASS, smoke PASS
- Choices: cleared the cache in TagCountController.Unpublish, the only unpublish path the repro used
- Fix landed comment: "Unpublishing a page now updates the tag counts straight away. This is expected in an upcoming release."

## #86
Cloud ignores the max tags setting. Approach: apply MaxTags in the shared query.
- v18: #144 (fix/apply-max-tags), review PASS, smoke PASS
- v17: #145, port adapted (v17 reads settings through IOptionsMonitor), review PASS, smoke PASS
- Choices: none
- Fix landed comment: "The cloud now shows at most the number of tags you set. This is expected in an upcoming release."
MD
cat > .umbraco-devkit/issues/RUN.md <<'MD'
# Backlog run: jodean/Umbraco.Community.TagCloud

Now: Nothing running
You: Stop 2, 3 rows
Next: Merge
MD
