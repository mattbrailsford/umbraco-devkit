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
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(args) + "\n")
def field(name):
    for i, a in enumerate(args):
        if a in ("-f", "-F") and args[i + 1].startswith(name + "="):
            return args[i + 1].split("=", 1)[1]
if args[:2] == ["api", "graphql"]:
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

    def state(self, issues, prs):
        with open(self.state_file, "w") as f:
            json.dump({"issues": issues, "prs": prs}, f)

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


if __name__ == "__main__":
    unittest.main()
