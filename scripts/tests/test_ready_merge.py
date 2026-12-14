"""Tests for pr-ready's ready-merge script (skills/pr-ready/scripts/ready-merge.mjs).

A stand-in gh logs every call, so each test reads back which gh commands ran and in what
order. Needs node; skipped without it.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "plugins",
                                       "umbraco-devkit", "skills", "pr-ready", "scripts",
                                       "ready-merge.mjs"))

FAKE_GH = """import os, sys
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
with open(os.path.join(here, "calls.log"), "a") as f:
    f.write(" ".join(args) + "\\n")
if args[:2] == ["pr", "view"]:
    print('{"isDraft": %s}' % ("true" if os.path.exists(os.path.join(here, "draft")) else "false"))
elif args[:2] == ["pr", "checks"]:
    if os.path.exists(os.path.join(here, "none")):
        sys.stderr.write("no checks reported on the 'x' branch\\n")
        sys.exit(1)
    sys.exit(0 if not os.path.exists(os.path.join(here, "failing")) else 1)
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ReadyMergeTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.gh = os.path.join(self.dir, "fake_gh.py")
        with open(self.gh, "w") as f:
            f.write(FAKE_GH)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def flag(self, name):
        open(os.path.join(self.dir, name), "w").close()

    def run_script(self, *args):
        env = dict(os.environ, READY_MERGE_GH=json.dumps([sys.executable, self.gh]))
        return subprocess.run(["node", SCRIPT, "--cwd", self.dir, *args],
                              capture_output=True, text=True, env=env)

    def calls(self):
        path = os.path.join(self.dir, "calls.log")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [l for l in f.read().splitlines() if not l.startswith("pr view")]

    def test_draft_gets_readied(self):
        self.flag("draft")
        p = self.run_script("88")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.calls(), ["pr ready 88"])

    def test_already_ready_is_not_readied_again(self):
        p = self.run_script("88")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.calls(), [])

    def test_success_runs_ready_checks_merge_in_order(self):
        self.flag("draft")
        p = self.run_script("88", "--merge", "squash")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.calls(), ["pr ready 88", "pr checks 88 --watch", "pr merge 88 --squash"])
        self.assertEqual(len(p.stdout.strip().splitlines()), 1)

    def test_failing_checks_means_no_merge(self):
        self.flag("draft")
        self.flag("failing")
        p = self.run_script("88", "--merge", "squash")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self.calls(), ["pr ready 88", "pr checks 88 --watch"])
        self.assertIn("not merged", p.stdout)

    def test_without_merge_there_are_no_checks_or_merge(self):
        self.flag("draft")
        self.run_script("88")
        self.assertFalse([c for c in self.calls() if "checks" in c or "merge" in c])

    def test_never_uses_admin(self):
        for method in ("squash", "merge", "rebase"):
            self.run_script("88", "--merge", method)
        merges = [c for c in self.calls() if c.startswith("pr merge")]
        self.assertEqual(len(merges), 3)
        self.assertFalse([c for c in merges if "--admin" in c])

    def test_no_ready_refuses_a_draft(self):
        self.flag("draft")
        p = self.run_script("88", "--merge", "squash", "--no-ready")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self.calls(), [])

    def test_no_ready_merges_a_ready_pr(self):
        p = self.run_script("88", "--merge", "squash", "--no-ready")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.calls(), ["pr checks 88 --watch", "pr merge 88 --squash"])

    def test_no_checks_is_reported_distinctly(self):
        self.flag("none")
        p = self.run_script("88", "--merge", "squash")
        self.assertEqual(p.returncode, 1)
        self.assertIn("no checks reported", p.stdout)
        self.assertEqual(self.calls(), ["pr checks 88 --watch"])

    def test_bad_arguments_exit_2(self):
        for args in (["--merge", "squash"], ["88", "--merge", "fast"], ["88", "--admin"], ["abc"]):
            self.assertEqual(self.run_script(*args).returncode, 2, args)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
