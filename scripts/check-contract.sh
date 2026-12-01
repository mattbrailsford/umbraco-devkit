#!/usr/bin/env bash
# Says whether the "Work state on GitHub" contract has moved on since the copy of its answer
# key in scripts/tests/fixtures/work-state-cases.json. Run it by hand before changing
# issue-labels, and now and then; it needs the network and `gh`, so CI doesn't run it.
#
# Usage: scripts/check-contract.sh
# Exit code: 0 the copy is current, 1 the contract has a newer revision (it says what to do),
# 2 couldn't check.

set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
copy="$repo_root/scripts/tests/fixtures/work-state-cases.json"

source_url=$(jq -r .source "$copy")
gist_id=$(sed -E 's#.*/([0-9a-f]{20,})/[0-9a-f]+$#\1#' <<<"$source_url")
pinned_rev=${source_url##*/}

latest=$(gh api "gists/$gist_id" 2>/dev/null) || { echo "Couldn't read the contract gist ($gist_id). Is gh signed in?"; exit 2; }
latest_rev=$(jq -r '.history[0].version' <<<"$latest")
latest_version=$(jq -r '.files["cases.json"].content | fromjson | .version' <<<"$latest")
pinned_version=$(jq -r .version "$copy")

if [[ "$latest_rev" == "$pinned_rev" ]]; then
  echo "Contract is current: version $pinned_version, revision ${pinned_rev:0:7}."
  exit 0
fi
if diff -q <(jq -S .cases "$copy") <(jq -r '.files["cases.json"].content' <<<"$latest" | jq -S .cases) >/dev/null; then
  echo "The contract's text changed (revision ${latest_rev:0:7}), but its cases didn't."
else
  echo "The contract's cases changed: version $pinned_version → $latest_version."
fi
echo "Read its Changes list, update issue-labels to match, then copy cases.json over"
echo "$copy with \"source\" set to https://gist.github.com/<owner>/$gist_id/$latest_rev."
exit 1
