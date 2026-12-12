"""Tests for issue-labels' script (skills/issue-labels/scripts/issue-labels.mjs).

gh is swapped for a stand-in (fake_gh below) that answers from a JSON file of issues and PRs
and records every call, so nothing touches GitHub. Needs node; skipped without it. Run with
`scripts/check-skill-scripts.sh`, or `python3 -m unittest discover -s scripts/tests`.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "plugins",
                                       "umbraco-devkit", "skills", "issue-labels", "scripts",
                                       "issue-labels.mjs"))

FAKE_GH = r'''
import json, os, sys
args = sys.argv[1:]
state = json.load(open(os.environ["FAKE_STATE"]))
tags = state.get("tags", [])
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(args) + "\n")
def field(name):
    for i, a in enumerate(args):
        if a in ("-f", "-F") and args[i + 1].startswith(name + "="):
            return args[i + 1].split("=", 1)[1]
if args[:1] == ["api"] and len(args) > 1 and args[1].startswith("repos/"):
    path = args[1].split("?")[0]
    if path.endswith("/tags"):
        print("\n".join(tags))
    elif "/compare/" in path:
        base, head = path.split("/compare/")[1].split("...")
        for k, v in state["prs"].items():
            rel = v.get("inRelease")
            if rel in tags and tags.index(base) < tags.index(rel) <= tags.index(head):
                print("sha-" + k.split("#")[1])
    elif "/commits/" in path and path.endswith("/pulls"):
        num = path.split("/commits/")[1].split("/")[0].replace("sha-", "")
        for k, v in state["prs"].items():
            if k.endswith("#" + num) and v["state"] == "MERGED":
                print(num)
elif args[:2] == ["issue", "comment"]:
    repo = args[args.index("-R") + 1]
    assert args[-2:] == ["--body-file", "-"], args
    with open(os.environ["FAKE_LOG"] + ".comments", "a") as c:
        c.write(json.dumps([repo + "#" + args[2], sys.stdin.read()]) + "\n")
elif args[:2] == ["api", "graphql"]:
    q = field("query")
    repo = field("owner") + "/" + field("name")
    n = int(field("n"))
    if "comments(" in q:
        issue = state["issues"].get(f"{repo}#{n}")
        node = None if issue is None else {
            "state": issue["state"],
            "comments": {"nodes": [{"body": b} for b in issue.get("comments", [])]}}
        print(json.dumps({"data": {"repository": {"issue": node}}}))
    elif "pullRequest(" in q:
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

    def state(self, issues, prs, tags=()):
        with open(self.state_file, "w") as f:
            json.dump({"issues": issues, "prs": prs, "tags": list(tags)}, f)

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

    def test_no_previous_tag_on_the_line_does_nothing(self):
        self.release(["v17.9.0", "v18.2.0"], PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    def test_no_previous_tag_on_the_line_says_why(self):
        out = self.release(["v17.9.0", "v18.2.0"], PRS, CLOSED, "v18.2.0", AFTER)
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

    def test_it_never_edits_or_closes_anything(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.writes(), [])

    def test_contract_released_comment_cases(self):
        with open(CASES, encoding="utf-8") as f:
            cases = json.load(f)["released_comments"]
        for case in cases:
            with self.subTest(case["name"]):
                for stale in (self.log + ".comments",):
                    if os.path.exists(stale):
                        os.remove(stale)
                line = f"- Release tags: {case['release_tags']}" if case["release_tags"] else ""
                issues = {"acme/pkg#30": {"state": "CLOSED", "labels": [], "comments": case["comments"]}}
                self.release(["v18.1.0", "v18.2.0", case["tag"]], PRS, issues, case["tag"], line)
                want = case["expect"]["comment"]
                self.assertEqual(self.posted(), [] if want is None else [("acme/pkg#30", want)])


if __name__ == "__main__":
    unittest.main()
