"""Tests for issue-labels' script (skills/issue-labels/scripts/issue-labels.mjs).

gh is swapped for a stand-in (fake_gh below) that answers from a JSON file of issues and PRs
and records every call, so nothing touches GitHub. Needs node; skipped without it. Run with
`scripts/check-skill-scripts.sh`, or `python3 -m unittest discover -s scripts/tests`.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "plugins",
                                       "umbraco-devkit", "skills", "issue-labels", "scripts",
                                       "issue-labels.mjs"))

FAKE_GH = r'''
import json, os, re, sys
args = sys.argv[1:]
STATE = os.environ["FAKE_STATE"]
state = json.load(open(STATE))
tags = state.get("tags", [])
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(args) + "\n")
def field(name):
    for i, a in enumerate(args):
        if a in ("-f", "-F") and args[i + 1].startswith(name + "="):
            return args[i + 1].split("=", 1)[1]
def save():
    json.dump(state, open(STATE, "w"))
def comments_of(issue):
    out = []
    for c in issue.setdefault("comments", []):
        if isinstance(c, str):
            state["next_id"] = state.get("next_id", 1000) + 1
            c = {"id": state["next_id"], "body": c}
        out.append(c)
    issue["comments"] = out
    return out
for _issue in state["issues"].values():
    comments_of(_issue)
def wrote(issue):
    # Another run's write lands right after this run's first write to the issue.
    other = issue.pop("after_first_write", None)
    if other:
        if "comments" in other:
            issue["comments"] = other["comments"]
        for l in other.get("labels", []):
            if l not in issue["labels"]:
                issue["labels"].append(l)
    save()
def find_comment(cid):
    for issue in state["issues"].values():
        for c in issue["comments"]:
            if c["id"] == cid:
                return issue, c
    return None, None
def rest():
    i, method = 1, "GET"
    if args[i] == "-X":
        method, i = args[i + 1], i + 2
    return method, args[i].split("?")[0]

if args[:1] == ["api"] and len(args) > 1 and args[1] != "graphql" and (args[1].startswith("repos/") or args[1] == "-X" and args[3].startswith("repos/")):
    method, path = rest()
    m = re.match(r"^repos/([^/]+/[^/]+)/(.*)$", path)
    repo, rest_path = m.group(1), m.group(2)
    if rest_path == "tags":
        commits = state.get("commits", {})
        print("\n".join(t + "\t" + commits.get(t, "sha-of-" + t) for t in tags))
    elif rest_path.startswith("compare/"):
        base, head = rest_path.split("compare/")[1].split("...")
        for k, v in state["prs"].items():
            if "ranges" in v:
                if head in v["ranges"]:
                    print("sha-" + k.split("#")[1])
                continue
            rel = v.get("inRelease")
            if rel in tags and tags.index(base) < tags.index(rel) <= tags.index(head):
                print("sha-" + k.split("#")[1])
    elif rest_path.startswith("commits/") and rest_path.endswith("/pulls"):
        num = rest_path.split("commits/")[1].split("/")[0].replace("sha-", "")
        for k, v in state["prs"].items():
            if k.endswith("#" + num) and v["state"] == "MERGED":
                print(num)
    elif re.match(r"^issues/comments/(\d+)$", rest_path):
        issue, c = find_comment(int(rest_path.rsplit("/", 1)[1]))
        if c is None:
            sys.exit(1)
        if method == "GET":
            print(json.dumps({"id": c["id"], "body": c["body"]}))
        elif method == "PATCH":
            c["body"] = json.loads(sys.stdin.read())["body"]
            wrote(issue)
        elif method == "DELETE":
            issue["comments"] = [x for x in issue["comments"] if x["id"] != c["id"]]
            wrote(issue)
    elif re.match(r"^issues/(\d+)/comments$", rest_path):
        issue = state["issues"][f"{repo}#{rest_path.split('/')[1]}"]
        for c in issue["comments"]:
            print(json.dumps({"id": c["id"], "body": c["body"]}))
    elif re.match(r"^issues/(\d+)/labels$", rest_path) and method == "POST":
        issue = state["issues"][f"{repo}#{rest_path.split('/')[1]}"]
        name = field("labels[]")
        state.setdefault("repo_labels", [])
        if name not in state["repo_labels"]:
            state["repo_labels"].append(name)
        if name not in issue["labels"]:
            issue["labels"].append(name)
        wrote(issue)
    elif re.match(r"^issues/(\d+)$", rest_path):
        issue = state["issues"].get(f"{repo}#{rest_path.split('/')[1]}")
        if issue is None:
            sys.stderr.write("gh: Not Found (HTTP 404)\n")
            sys.exit(1)
        if issue.get("read_error"):
            sys.stderr.write("gh: Bad Gateway (HTTP 502)\n")
            sys.exit(1)
        print(json.dumps({"state": issue["state"].lower(), "labels": issue["labels"]}))
elif args[:2] == ["issue", "comment"]:
    repo = args[args.index("-R") + 1]
    assert args[-2:] == ["--body-file", "-"], args
    body = sys.stdin.read()
    with open(os.environ["FAKE_LOG"] + ".comments", "a") as c:
        c.write(json.dumps([repo + "#" + args[2], body]) + "\n")
    issue = state["issues"][repo + "#" + args[2]]
    state["next_id"] = state.get("next_id", 1000) + 1
    issue["comments"].append({"id": state["next_id"], "body": body})
    wrote(issue)
elif args[:2] == ["api", "graphql"]:
    q = field("query")
    repo = field("owner") + "/" + field("name")
    n = int(field("n"))
    if "pullRequest(" in q:
        pr = state["prs"].get(f"{repo}#{n}")
        node = None if pr is None else {
            "number": n, "state": pr["state"],
            "closingIssuesReferences": {"nodes": [
                {"number": int(r.split("#")[1]), "repository": {"nameWithOwner": r.split("#")[0]}}
                for r in pr.get("closes", [])]}}
        print(json.dumps({"data": {"repository": {"pullRequest": node}}}))
    else:
        issue = state["issues"].get(f"{repo}#{n}")
        node = None if issue is None else {
            "number": n, "state": issue["state"],
            "labels": {"nodes": [{"name": l} for l in issue["labels"]]},
            "closedByPullRequestsReferences": {"nodes": [
                {"number": int(r.split("#")[1]), "state": state["prs"][r]["state"],
                 "repository": {"nameWithOwner": r.split("#")[0]},
                 "labels": {"nodes": [{"name": l} for l in state["prs"][r].get("labels", [])]}}
                for r in issue.get("prs", [])]}}
        print(json.dumps({"data": {"repository": {"issue": node}}}))
elif args[:2] == ["issue", "list"]:
    repo = args[args.index("-R") + 1]
    print(json.dumps([{"number": int(k.split("#")[1])} for k, v in state["issues"].items()
                      if k.startswith(repo + "#") and v["state"] == "OPEN"]))
elif args[:2] == ["api", "-X"]:
    print(json.dumps({"total_count": 3}))
else:
    print("")
'''

CLAUDE_MD = """# Thing

## Issue tracker

- Type: GitHub Issues
- Location: this repo, `acme/pkg`
- Access: `gh`
- State labels: default
- Hold label: `flag/held`
"""


class Harness(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.fake = os.path.join(self.dir, "fake_gh.py")
        with open(self.fake, "w") as f:
            f.write(FAKE_GH)
        self.state_file = os.path.join(self.dir, "state.json")
        self.log = os.path.join(self.dir, "log.jsonl")
        self.claude_md = os.path.join(self.dir, "CLAUDE.md")
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD)

    def state(self, issues, prs, tags=(), commits=None):
        with open(self.state_file, "w") as f:
            json.dump({"issues": issues, "prs": prs, "tags": list(tags), "commits": commits or {}}, f)

    def final_state(self):
        with open(self.state_file) as f:
            return json.load(f)

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [json.loads(l) for l in f]

    def run_script(self, *args):
        env = dict(os.environ, ISSUE_LABELS_GH=json.dumps([sys.executable, self.fake]),
                   FAKE_STATE=self.state_file, FAKE_LOG=self.log)
        return subprocess.run(["node", SCRIPT, *args, "--claude-md", self.claude_md],
                              capture_output=True, text=True, env=env)

    def writes(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            calls = [json.loads(l) for l in f]
        return [c for c in calls if c[:2] in (["issue", "edit"], ["issue", "close"])]

    def posted(self):
        path = self.log + ".comments"
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [tuple(json.loads(l)) for l in f]

    def check(self, issue):
        out = self.run_script("check", issue, "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)[0]



@unittest.skipUnless(shutil.which("node"), "node is not installed")
class IssueLabelsTests(Harness):
    def test_open_pr_wants_in_progress(self):
        self.state({"acme/pkg#1": {"state": "OPEN", "labels": ["bug", "state/ready"], "prs": ["acme/pkg#10"]}},
                   {"acme/pkg#10": {"state": "OPEN"}})
        r = self.check("1")
        self.assertEqual(r["expected"], "state/in-progress")
        self.assertEqual(r["change"], {"add": ["state/in-progress"], "remove": ["state/ready"], "close": False})

    def test_merged_not_held_closes_and_drops_label(self):
        self.state({"acme/pkg#2": {"state": "OPEN", "labels": ["bug", "state/in-progress"], "prs": ["acme/pkg#11"]}},
                   {"acme/pkg#11": {"state": "MERGED"}})
        r = self.check("#2")
        self.assertIsNone(r["expected"])
        self.assertEqual(r["change"], {"add": [], "remove": ["state/in-progress"], "close": True})

    def test_merged_and_held_stays_in_progress(self):
        self.state({"acme/pkg#3": {"state": "OPEN", "labels": ["state/in-progress"], "prs": ["acme/pkg#12"]}},
                   {"acme/pkg#12": {"state": "MERGED", "labels": ["flag/held"]}})
        r = self.check("acme/pkg#3")
        self.assertEqual(r["expected"], "state/in-progress")
        self.assertIsNone(r["change"])

    def test_one_of_several_lines_still_open(self):
        self.state({"acme/pkg#4": {"state": "OPEN", "labels": ["state/in-progress"],
                                   "prs": ["acme/pkg#13", "acme/pkg#14"]}},
                   {"acme/pkg#13": {"state": "MERGED"}, "acme/pkg#14": {"state": "OPEN"}})
        self.assertIsNone(self.check("4")["change"])

    def test_pr_closed_without_merge_is_ignored(self):
        self.state({"acme/pkg#5": {"state": "OPEN", "labels": ["state/ready"], "prs": ["acme/pkg#15"]}},
                   {"acme/pkg#15": {"state": "CLOSED"}})
        r = self.check("5")
        self.assertEqual(r["expected"], "no opinion")
        self.assertIsNone(r["change"])

    def test_closed_issue_loses_state_label(self):
        self.state({"acme/pkg#6": {"state": "CLOSED", "labels": ["state/in-progress"], "prs": []}}, {})
        self.assertEqual(self.check("6")["change"], {"add": [], "remove": ["state/in-progress"], "close": False})

    def test_check_never_writes(self):
        self.state({"acme/pkg#2": {"state": "OPEN", "labels": ["state/in-progress"], "prs": ["acme/pkg#11"]}},
                   {"acme/pkg#11": {"state": "MERGED"}})
        self.check("2")
        self.assertEqual(self.writes(), [])

    def test_fix_edits_and_closes(self):
        self.state({"acme/pkg#2": {"state": "OPEN", "labels": ["state/in-progress"], "prs": ["acme/pkg#11"]}},
                   {"acme/pkg#11": {"state": "MERGED"}})
        out = self.run_script("fix", "2")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(self.writes(), [
            ["issue", "edit", "2", "-R", "acme/pkg", "--remove-label", "state/in-progress"],
            ["issue", "close", "2", "-R", "acme/pkg", "--reason", "completed"],
        ])

    def test_sync_pr_handles_cross_repo_issues(self):
        self.state({"acme/issues#7": {"state": "OPEN", "labels": ["state/in-progress"], "prs": ["acme/pkg#16"]}},
                   {"acme/pkg#16": {"state": "MERGED", "closes": ["acme/issues#7"]}})
        out = self.run_script("sync-pr", "acme/pkg#16")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(["issue", "close", "7", "-R", "acme/issues", "--reason", "completed"], self.writes())

    def test_sync_pr_skips_unmerged(self):
        self.state({}, {"acme/pkg#17": {"state": "OPEN", "closes": []}})
        out = self.run_script("sync-pr", "acme/pkg#17")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("isn't merged", out.stdout)
        self.assertEqual(self.writes(), [])

    def test_mapped_label_names(self):
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD.replace("State labels: default",
                                      "State labels: ready → status/accepted, in-progress → status/doing"))
        self.state({"acme/pkg#8": {"state": "OPEN", "labels": ["status/accepted"], "prs": ["acme/pkg#18"]}},
                   {"acme/pkg#18": {"state": "OPEN"}})
        self.assertEqual(self.check("8")["change"],
                         {"add": ["status/doing"], "remove": ["status/accepted"], "close": False})

    def test_no_hold_label_means_merged_ships(self):
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD.replace("- Hold label: `flag/held`\n", ""))
        self.state({"acme/pkg#9": {"state": "OPEN", "labels": ["state/in-progress"], "prs": ["acme/pkg#19"]}},
                   {"acme/pkg#19": {"state": "MERGED", "labels": ["flag/held"]}})
        self.assertTrue(self.check("9")["close"])

    def test_board_counts_each_row(self):
        self.state({}, {})
        out = self.run_script("board", "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        rows = json.loads(out.stdout)["rows"]
        self.assertEqual(set(rows), {"To triage", "Needs decision", "Needs investigation", "Waiting",
                                     "Ready", "In progress"})

    def test_bad_usage_exits_2(self):
        self.state({}, {})
        self.assertEqual(self.run_script("nonsense").returncode, 2)


CASES = os.path.join(os.path.dirname(__file__), "fixtures", "work-state-cases.json")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ContractCaseTests(Harness):
    """Runs the "Work state on GitHub" contract's answer key (fixtures/work-state-cases.json,
    copied from the contract revision named in its `source`) through `check`."""

    def test_contract_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["cases"]
        for case in cases:
            with self.subTest(case["name"]):
                cfg = case["config"]
                md = CLAUDE_MD.replace("- Hold label: `flag/held`\n",
                                       f"- Hold label: `{cfg['hold']}`\n" if cfg.get("hold") else "")
                if cfg.get("state_labels"):
                    md = md.replace("State labels: default", "State labels: " + ", ".join(
                        f"{k} → {v}" for k, v in cfg["state_labels"].items()))
                with open(self.claude_md, "w", encoding="utf-8") as f:
                    f.write(md)
                prs = {f"acme/pkg#{100 + i}": {"state": p["state"].upper(), "labels": p["labels"]}
                       for i, p in enumerate(case["prs"])}
                self.state({"acme/pkg#1": {"state": case["issue"]["state"].upper(),
                                           "labels": case["issue"]["labels"], "prs": list(prs)}}, prs)
                r = self.check("1")
                want = case["expect"]
                if want["label"] == "unchanged":
                    self.assertEqual(r["expected"], "no opinion")
                    self.assertIsNone(r["change"])
                else:
                    self.assertEqual(r["expected"], want["label"])
                    self.assertEqual(r["close"], want["close"])
                    labels = [l for l in case["issue"]["labels"] if l not in (r["change"] or {}).get("remove", [])]
                    labels += (r["change"] or {}).get("add", [])
                    state = set((cfg.get("state_labels") or {}).values()) | {
                        "state/" + s for s in ("needs-investigation", "needs-info", "needs-decision",
                                               "blocked", "ready", "in-progress")}
                    left = [l for l in labels if l in state]
                    self.assertEqual(left, [want["label"]] if want["label"] else [])


AFTER = "- Release tags: v{version}, after deploy"
BEFORE = "- Release tags: v{version}, before deploy"
TAGS = ["v18.1.0", "v18.2.0"]
PRS = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0"}}
CLOSED = {"acme/pkg#30": {"state": "CLOSED", "labels": [], "comments": []}}
RELEASED = "Released in 18.2.0.\n\n<!-- released: 18.2.0 -->"


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class Feature_WI7_TellFixedIssuesWhichRelease(Harness):

    def release(self, tags, prs, issues, tag, release_tags_line, *extra):
        md = CLAUDE_MD.replace("- Hold label: `flag/held`\n",
                               "- Hold label: `flag/held`\n" + (release_tags_line + "\n" if release_tags_line else ""))
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(md)
        self.state(issues, prs, tags)
        out = self.run_script("sync-release", tag, *extra)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    # Happy path

    def test_AC1_a_closed_fixed_issue_gets_the_released_comment(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [("acme/pkg#30", RELEASED)])

    def test_AC2_a_tag_made_before_deploy_says_releasing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", BEFORE)
        self.assertTrue(self.posted()[0][1].startswith("Releasing in 18.2.0."))

    # Sad path and edges

    def test_AC4_a_second_run_posts_nothing(self):
        marked = {"acme/pkg#30": {"state": "CLOSED", "labels": [], "comments": [RELEASED]}}
        self.release(TAGS, PRS, marked, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    def test_AC5_an_open_fixed_issue_gets_no_comment(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    def test_AC5_an_open_fixed_issue_keeps_its_labels(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertEqual(self.writes(), [])

    def test_AC5_an_open_fixed_issue_is_listed_as_skipped(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        out = self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertIn("acme/pkg#31", out)

    def test_R18_a_tag_off_the_pattern_does_nothing(self):
        self.release(TAGS + ["nightly-42"], PRS, CLOSED, "nightly-42", AFTER)
        self.assertEqual(self.posted(), [])

    def test_R18_a_tag_off_the_pattern_says_why(self):
        out = self.release(TAGS + ["nightly-42"], PRS, CLOSED, "nightly-42", AFTER)
        self.assertIn("doesn't match", out)

    def test_R18_no_release_tags_line_does_nothing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", "")
        self.assertEqual(self.posted(), [])

    def test_R18_no_release_tags_line_says_why(self):
        out = self.release(TAGS, PRS, CLOSED, "v18.2.0", "")
        self.assertIn("No `Release tags` line", out)

    def test_R18_a_none_release_tags_line_does_nothing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", "- Release tags: none")
        self.assertEqual(self.posted(), [])

    def test_R18_a_none_release_tags_line_says_so(self):
        out = self.release(TAGS, PRS, CLOSED, "v18.2.0", "- Release tags: none")
        self.assertIn("Release tags is none", out)

    def test_a_final_release_skips_prerelease_tags_as_its_base(self):
        # #50 shipped only in the rc; the final must still tell its issue.
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0-rc.1"}}
        self.release(["v18.1.0", "v18.2.0-rc.1", "v18.2.0"], prs, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [("acme/pkg#30", RELEASED)])

    def test_a_prerelease_uses_the_highest_lower_tag_even_a_prerelease(self):
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0-rc.1"}}
        self.release(["v18.1.0", "v18.2.0-rc.1", "v18.2.0-rc.2"], prs, CLOSED, "v18.2.0-rc.2", AFTER)
        self.assertEqual(self.posted(), [])

    def test_prerelease_numbers_compare_as_numbers(self):
        # rc.2 is below rc.10, so rc.10's base is rc.2 and rc.2's PR is not told again.
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0-rc.2"},
               "acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0-rc.10"}}
        issues = dict(CLOSED, **{"acme/pkg#31": {"state": "CLOSED", "labels": [], "comments": []}})
        self.release(["v18.1.0", "v18.2.0-rc.2", "v18.2.0-rc.10"], prs, issues, "v18.2.0-rc.10", AFTER)
        self.assertEqual([i for i, _ in self.posted()], ["acme/pkg#31"])

    def test_the_first_release_on_a_new_line_is_measured_from_the_highest_earlier_tag(self):
        # 1.6: with no earlier tag on 18.x, the highest earlier tag on any line is the base.
        self.release(["v17.9.0", "v18.2.0"], PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [("acme/pkg#30", RELEASED)])

    def test_no_earlier_release_tag_at_all_does_nothing(self):
        self.release(["v18.2.0"], PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    def test_no_earlier_release_tag_at_all_says_why(self):
        out = self.release(["v18.2.0"], PRS, CLOSED, "v18.2.0", AFTER)
        self.assertIn("No earlier release tag", out)

    def test_the_previous_tag_is_the_highest_lower_one_on_the_line(self):
        # v18.1.0's PR is already out; only v18.2.0's PR (after v18.1.1) may be told.
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.1.1"},
               "acme/pkg#52": {"state": "MERGED", "closes": ["acme/pkg#32"], "inRelease": "v18.2.0"}}
        issues = dict(CLOSED, **{"acme/pkg#32": {"state": "CLOSED", "labels": [], "comments": []}})
        self.release(["v18.1.0", "v18.1.1", "v19.0.0", "v18.2.0"], prs, issues, "v18.2.0", AFTER)
        self.assertEqual([i for i, _ in self.posted()], ["acme/pkg#32"])

    def test_dry_run_posts_nothing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER, "--dry-run")
        self.assertEqual(self.posted(), [])

    def test_dry_run_says_what_it_would_post(self):
        out = self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER, "--dry-run")
        self.assertIn("would post to acme/pkg#30", out)

    def test_an_issue_in_another_repo_is_commented_there(self):
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/issues#9"], "inRelease": "v18.2.0"}}
        issues = {"acme/issues#9": {"state": "CLOSED", "labels": [], "comments": []}}
        self.release(TAGS, prs, issues, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [("acme/issues#9", RELEASED)])

    def test_an_issue_fixed_by_two_prs_gets_one_comment(self):
        prs = dict(PRS, **{"acme/pkg#53": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0"}})
        self.release(TAGS, prs, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(len(self.posted()), 1)

    def test_it_never_closes_an_issue_or_edits_its_state_label(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.writes(), [])


def split_tag(pattern, tag):
    """The package and version of a tag made from a Release tags pattern (test helper)."""
    before = pattern.split("{version}")[0]
    if "{package}" in before:
        sep = before.replace("{package}", "")
        m = re.match(r"^(.*?)%s(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)$" % re.escape(sep), tag)
        return m.group(1), m.group(2)
    return "", tag[len(before):]


def fmt(pattern, pkg, version):
    return pattern.replace("{package}", pkg).replace("{version}", version)


def released_body(names, word="Released"):
    names = list(names)
    listed = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return f"{word} in {listed}.\n\n" + "".join(f"<!-- released: {n} -->" for n in names)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ContractReleaseCaseTests(Harness):
    """Runs the contract's released_comments, release_labels, release_range, release_races and
    release_duplicates cases through `sync-release`, with the tags, PRs and comments each case names."""

    def run_release(self, case, issue_state="closed", labels=(), comments=(), read_back=None,
                    release_labels=None, other_packages=(), added_by_another_run=()):
        for stale in (self.log, self.log + ".comments"):
            if os.path.exists(stale):
                os.remove(stale)
        line = case["release_tags"]
        lines = ""
        if line:
            lines += f"- Release tags: {line}\n"
        if release_labels:
            lines += f"- Release labels: {release_labels}\n"
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD + lines)
        pattern = line.split(",")[0] if line else "v{version}"
        tag = case["tag"]
        group = [tag] + list(case.get("same_commit_tags", []))
        fixing = [t for t in group if t not in case.get("same_commit_tags_not_fixing", [])]
        # An earlier tag per package, so every release has a range to be measured on.
        pkgs = {split_tag(pattern, t)[0] for t in group} | set(other_packages)
        baselines = [fmt(pattern, p, "0.0.1") for p in sorted(pkgs)]
        tags = baselines + group
        commits = {t: "same-commit" for t in group}
        issue = {"state": issue_state, "labels": list(labels),
                 "comments": [{"id": 100 + i, "body": b} for i, b in enumerate(comments)]}
        if read_back is not None or added_by_another_run:
            issue["after_first_write"] = {}
            if read_back is not None:
                issue["after_first_write"]["comments"] = [{"id": 100 + i, "body": b} for i, b in enumerate(read_back)]
            if added_by_another_run:
                issue["after_first_write"]["labels"] = list(added_by_another_run)
        prs = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "ranges": fixing}}
        self.state({"acme/pkg#30": issue}, prs, tags, commits)
        out = self.run_script("sync-release", tag)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def final_comments(self):
        return {c["id"]: c["body"] for c in self.final_state()["issues"]["acme/pkg#30"]["comments"]}

    def assert_comment_outcome(self, case, comments, read_back):
        expect = case["expect"]
        ref = read_back if read_back is not None else comments
        ref_ids = {100 + i: b for i, b in enumerate(ref)}
        final = self.final_comments()
        deleted_ok = {100 + d for d in expect.get("deleted", [])}
        removed = set(ref_ids) - set(final)
        # The contract lets a tool delete fewer; this one deletes every duplicate it may.
        self.assertEqual(removed, deleted_ok)
        want = expect["comment"]
        if want is None:
            self.assertEqual(final, {100 + i: b for i, b in enumerate(comments)})
            return
        if "edits" in expect:
            self.assertEqual(final[100 + expect["edits"]], want)
            others = {k: v for k, v in final.items() if k != 100 + expect["edits"]}
            self.assertEqual(others, {k: v for k, v in ref_ids.items()
                                      if k != 100 + expect["edits"] and k in final})
        else:
            added = [b for k, b in final.items() if k not in ref_ids]
            self.assertEqual(added, [want])
            self.assertEqual({k: v for k, v in final.items() if k in ref_ids}, ref_ids)

    def run_comment_case(self, case):
        comments = case["comments"]
        read_back = case.get("comments_on_read_back")
        self.run_release(case, comments=comments, read_back=read_back)
        self.assert_comment_outcome(case, comments, read_back)
        return read_back

    def test_contract_released_comment_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["released_comments"]
        for case in cases:
            with self.subTest(case["name"]):
                self.run_comment_case(case)

    def test_contract_release_duplicate_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["release_duplicates"]
        for case in cases:
            with self.subTest(case["name"]):
                self.run_comment_case(case)

    def test_contract_release_race_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["release_races"]
        for case in cases:
            with self.subTest(case["name"]):
                read_back = self.run_comment_case(case)
                writes = [c for c in self.calls() if c[:2] == ["issue", "comment"]
                          or (c[:2] == ["api", "-X"] and c[2] == "PATCH")]
                self.assertLessEqual(len(writes), 2 if read_back is not None else 1)

    def test_contract_release_label_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["release_labels"]
        for case in cases:
            with self.subTest(case["name"]):
                issue = case["issue"]
                comments = []
                if issue.get("comment_marker_versions"):
                    comments = [released_body(issue["comment_marker_versions"])]
                out = self.run_release(
                    case, issue_state=issue["state"], labels=issue["labels"], comments=comments,
                    release_labels=case["release_labels"],
                    other_packages=case.get("other_packages", []),
                    added_by_another_run=issue.get("added_by_another_run", []))
                labels = self.final_state()["issues"]["acme/pkg#30"]["labels"]
                self.assertEqual(sorted(labels), sorted(case["expect"]["labels_after"]))
                self.assertEqual("no release label written" in out, case["expect"].get("says", False), out)
                self.assertEqual("still open" in out, case["expect"]["skipped"], out)
                self.assertEqual([c for c in self.calls() if c[:2] in (["issue", "edit"], ["issue", "close"])], [])
                if os.path.exists(self.log):
                    os.remove(self.log)

    def test_contract_release_range_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["release_range"]
        for case in cases:
            with self.subTest(case["name"]):
                with open(self.claude_md, "w", encoding="utf-8") as f:
                    f.write(CLAUDE_MD + f"- Release tags: {case['release_tags']}\n")
                self.state({}, {}, case["tags"], {t: "sha-" + t for t in case["tags"]})
                out = self.run_script("sync-release", case["tag"])
                self.assertEqual(out.returncode, 0, out.stderr)
                m = re.search(r"^%s: \d+ issue\(s\) fixed since (\S+)$" % re.escape(case["tag"]), out.stdout, re.M)
                self.assertEqual(m.group(1) if m else None, case["expect"]["previous"], out.stdout)
                if not m:
                    self.assertIn("No earlier release tag", out.stdout)

    def test_a_release_label_is_only_ever_added(self):
        case = {"release_tags": "v{version}, after deploy", "tag": "v18.2.1"}
        self.run_release(case, labels=["bug", "release/17.3.1"], release_labels="release/{version}")
        adds = [c for c in self.calls() if c[:3] == ["api", "-X", "POST"]]
        self.assertEqual(adds, [["api", "-X", "POST", "repos/acme/pkg/issues/30/labels", "-f", "labels[]=release/18.2.1"]])
        self.assertEqual([c for c in self.calls() if "DELETE" in c and "labels" in " ".join(c)], [])

    def test_it_handles_every_release_tag_on_the_commit_in_one_run(self):
        case = {"release_tags": "{package}@{version}, after deploy", "tag": "Pkg.A@17.2.0",
                "same_commit_tags": ["Pkg.B@17.2.0"]}
        self.run_release(case, comments=[])
        self.assertEqual(len([c for c in self.calls() if c[:2] == ["issue", "comment"]]), 1)

    def test_a_release_label_pattern_equal_to_a_mapped_type_label_is_ignored(self):
        case = {"release_tags": "v{version}, after deploy", "tag": "v18.2.1"}
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD + "- Type labels: enhancement → type/feature\n")
        self.state({"acme/pkg#30": {"state": "closed", "labels": [], "comments": []}},
                   {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "ranges": ["v18.2.1"]}},
                   ["v0.0.1", "v18.2.1"])
        with open(self.claude_md, "a", encoding="utf-8") as f:
            f.write("- Release tags: v{version}, after deploy\n- Release labels: type/feature{version}\n")
        out = self.run_script("sync-release", "v18.2.1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("no release label written", out.stdout)
        self.assertEqual(self.final_state()["issues"]["acme/pkg#30"]["labels"], [])

    def test_an_issue_read_that_fails_other_than_404_fails_the_run_and_writes_nothing(self):
        case = {"release_tags": "v{version}, after deploy", "tag": "v18.2.1"}
        self.run_release(case)
        state = self.final_state()
        state["issues"]["acme/pkg#30"] = {"state": "closed", "labels": [], "comments": [], "read_error": True}
        with open(self.state_file, "w") as f:
            json.dump(state, f)
        os.remove(self.log)
        out = self.run_script("sync-release", "v18.2.1")
        self.assertEqual(out.returncode, 1)
        self.assertEqual(self.final_state()["issues"]["acme/pkg#30"]["comments"], [])
        self.assertEqual([c for c in self.calls() if c[:2] == ["issue", "comment"]], [])

    def test_a_missing_issue_is_skipped(self):
        case = {"release_tags": "v{version}, after deploy", "tag": "v18.2.1"}
        self.run_release(case)
        state = self.final_state()
        del state["issues"]["acme/pkg#30"]
        with open(self.state_file, "w") as f:
            json.dump(state, f)
        out = self.run_script("sync-release", "v18.2.1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("not found, skipped", out.stdout)

    def test_a_trigger_tag_missing_from_the_tag_list_is_handled_alone(self):
        with open(self.claude_md, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD + AFTER + "\n")
        self.state({}, {}, ["v18.1.0"])
        out = self.run_script("sync-release", "v18.2.0")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("isn't in the repo's tag list", out.stdout)
        self.assertIn("fixed since v18.1.0", out.stdout)

    def test_dry_run_writes_no_comment_or_label(self):
        case = {"release_tags": "v{version}, after deploy", "tag": "v18.2.1"}
        self.run_release(case, release_labels="release/{version}")
        # run_release ran for real; now a dry run on a fresh issue
        state = self.final_state()
        state["issues"]["acme/pkg#30"] = {"state": "closed", "labels": [], "comments": []}
        with open(self.state_file, "w") as f:
            json.dump(state, f)
        if os.path.exists(self.log):
            os.remove(self.log)
        out = self.run_script("sync-release", "v18.2.1", "--dry-run")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("would post", out.stdout)
        self.assertIn("would add label release/18.2.1", out.stdout)
        self.assertEqual([c for c in self.calls() if c[0] != "api" or "-X" in c], [])


if __name__ == "__main__":
    unittest.main()
