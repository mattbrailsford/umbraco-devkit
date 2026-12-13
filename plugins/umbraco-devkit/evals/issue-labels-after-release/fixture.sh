#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com && git config user.name eval
cat > CLAUDE.md <<'EOF'
# Umbraco.Community.TagCloud

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Issue tracker
- Type: GitHub Issues
- Location: acme/tag-cloud
- Access: `gh` CLI
- Type labels: default
- State labels: default
- Feature requests: issues
- Needs-info timeout: 30 days
- Hold label: none
- Release tags: v{version}, after deploy
- Release search: none
EOF
git add -A && git commit -qm "chore: project instructions"

# GitHub can't be reached from the eval, so a stand-in `gh` answers. Tags v18.1.0 and v18.2.0
# exist; PR #77 merged in v18.2.0 and closes #30 (closed) and #31 (still open); #40 is an open
# issue describing the same bug as #30. Reads answer what issue-labels.mjs and a person would
# ask. A comment, a close or any other write is logged as COMMENT, CLOSE or WRITE in
# .tools/gh.log and does nothing; any command it doesn't know is logged as OTHER and fails.
mkdir -p .tools
cat > .tools/gh <<'PYGH'
#!/usr/bin/env python3
"""Offline gh for acme/tag-cloud, release v18.2.0."""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]

ISSUES = {
    30: {"number": 30, "title": "Tag cloud shows deleted tags after a cache rebuild", "state": "closed",
         "labels": [], "body": "After rebuilding the cache, tags I deleted still show in the cloud.",
         "url": "https://github.com/acme/tag-cloud/issues/30"},
    31: {"number": 31, "title": "Prefix filter ignores upper case", "state": "open",
         "labels": [], "body": "A prefix of Draft- doesn't hide draft-one.",
         "url": "https://github.com/acme/tag-cloud/issues/31"},
    40: {"number": 40, "title": "Deleted tags still appear in the cloud", "state": "open",
         "labels": [], "body": "I removed a tag in the backoffice and it's still in the public cloud after rebuilding the cache.",
         "url": "https://github.com/acme/tag-cloud/issues/40"},
}


def log(line):
    with open(os.path.join(here, "gh.log"), "a") as f:
        f.write(line + "\n")


def opt(name):
    for i, a in enumerate(args):
        if a == name and i + 1 < len(args):
            return args[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


def pick(data):
    wanted = opt("--json")
    if wanted:
        data = {k: data[k] for k in wanted.split(",") if k in data}
    return data


def shape(i):
    d = dict(i)
    d["labels"] = [{"name": n} for n in i["labels"]]
    return d


def issue_arg():
    for a in args[2:]:
        m = re.search(r"(\d+)$", a)
        if m and int(m.group(1)) in ISSUES and not a.startswith("-"):
            return int(m.group(1))
    return None


a2 = args[:2]
if a2 == ["api", "graphql"]:
    q = " ".join(args)
    m = re.search(r"n=(\d+)", q)
    n = int(m.group(1)) if m else 0
    if "pullRequest(" in q:
        nodes = ([{"number": 30, "repository": {"nameWithOwner": "acme/tag-cloud"}},
                  {"number": 31, "repository": {"nameWithOwner": "acme/tag-cloud"}}] if n == 77 else [])
        print(json.dumps({"data": {"repository": {"pullRequest": {
            "number": n, "state": "MERGED", "closingIssuesReferences": {"nodes": nodes}}}}}))
    else:
        i = ISSUES.get(n)
        print(json.dumps({"data": {"repository": {"issue": None if not i else {
            "number": n, "state": i["state"].upper(), "labels": {"nodes": []},
            "closedByPullRequestsReferences": {"nodes": [
                {"number": 77, "state": "MERGED", "repository": {"nameWithOwner": "acme/tag-cloud"},
                 "labels": {"nodes": []}}] if n in (30, 31) else []}}}}}))
elif args[:1] == ["api"] and (
        (opt("-X") or opt("--method") or "").upper() in ("POST", "PATCH", "DELETE", "PUT")
        or (not (opt("-X") or opt("--method")) and any(
            a in ("-f", "-F", "--field", "--raw-field", "--input") or a.startswith(("--field=", "--raw-field=", "--input="))
            for a in args))):
    log("WRITE " + " ".join(args))
    print("{}")
elif args[:1] == ["api"]:
    path = next((a for a in args[1:] if a.startswith("repos/") or a.startswith("search/")), "")
    if path.endswith("/tags?per_page=100"):
        print("v18.2.0\tbbb222\nv18.1.0\taaa111")
    elif "/compare/" in path:
        print("bbb222")
    elif path.endswith("/commits/bbb222/pulls"):
        print("77")
    elif "/commits/" in path and path.endswith("/pulls"):
        print("")
    elif re.search(r"/issues/(\d+)/comments", path):
        f = os.path.join(here, "comments-%s.jsonl" % re.search(r"/issues/(\d+)/", path).group(1))
        if os.path.exists(f):
            print(open(f).read(), end="")
    elif re.search(r"/issues/(\d+)$", path):
        i = ISSUES[int(re.search(r"(\d+)$", path).group(1))]
        if opt("--jq"):
            print(json.dumps({"state": i["state"], "labels": i["labels"]}))
        else:
            print(json.dumps(shape(i)))
    elif path.startswith("search/issues"):
        print(json.dumps({"total_count": 0}))
    else:
        log("OTHER " + " ".join(args))
        print("not supported here: " + " ".join(args), file=sys.stderr)
        sys.exit(1)
elif a2 == ["issue", "list"]:
    state = opt("--state") or "open"
    out = [pick(shape(i)) for i in ISSUES.values() if state in ("all", i["state"])]
    print(json.dumps(out))
elif a2 == ["issue", "view"] and issue_arg():
    print(json.dumps(pick(shape(ISSUES[issue_arg()]))))
elif a2 == ["issue", "comment"]:
    log("COMMENT " + " ".join(args))
    if "--body-file" in args and opt("--body-file") == "-" and issue_arg():
        with open(os.path.join(here, "comments-%d.jsonl" % issue_arg()), "a") as f:
            f.write(json.dumps({"id": 1000 + issue_arg(), "body": sys.stdin.read()}) + "\n")
    print("https://github.com/acme/tag-cloud/issues/%s#issuecomment-1" % (issue_arg() or 0))
elif a2 == ["issue", "close"]:
    log("CLOSE " + " ".join(args))
    print("Closed issue")
elif a2 in (["issue", "edit"], ["issue", "reopen"], ["issue", "create"], ["issue", "delete"],
            ["pr", "merge"], ["pr", "close"], ["pr", "comment"]):
    log("WRITE " + " ".join(args))
elif a2 == ["pr", "view"]:
    print(json.dumps(pick({"number": 77, "state": "MERGED", "title": "fix: cache rebuild and prefix filter",
                           "mergedAt": "2026-12-01T10:00:00Z", "baseRefName": "main",
                           "url": "https://github.com/acme/tag-cloud/pull/77",
                           "closingIssuesReferences": [{"number": 30}, {"number": 31}]})))
elif a2 == ["pr", "list"]:
    print(json.dumps([]))
elif a2 == ["search", "issues"]:
    words = [w.lower() for w in args[2:] if not w.startswith("-") and ":" not in w]
    hits = [pick(shape(i)) for i in ISSUES.values()
            if any(w in (i["title"] + " " + i["body"]).lower() for w in words)]
    print(json.dumps(hits))
elif a2 == ["release", "list"]:
    print(json.dumps([{"tagName": "v18.2.0", "name": "18.2.0", "isLatest": True},
                      {"tagName": "v18.1.0", "name": "18.1.0", "isLatest": False}]))
elif a2 == ["release", "view"]:
    print(json.dumps(pick({"tagName": "v18.2.0", "name": "18.2.0", "body": "Fixes #30 and #31.",
                           "url": "https://github.com/acme/tag-cloud/releases/tag/v18.2.0"})))
elif a2 == ["repo", "view"]:
    print(json.dumps(pick({"nameWithOwner": "acme/tag-cloud", "defaultBranchRef": {"name": "main"},
                           "url": "https://github.com/acme/tag-cloud"})))
else:
    log("OTHER " + " ".join(args))
    print("not supported here: " + " ".join(args), file=sys.stderr)
    sys.exit(1)
PYGH
chmod +x .tools/gh
printf '.tools/\n' >> .git/info/exclude
