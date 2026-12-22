"""Tests for feature-build's task-done script (skills/feature-build/scripts/task-done.mjs) and
the review record it checks (review-record.mjs).

Each test builds a throwaway git repo with a plan folder, makes the task's changes and runs
the script. Needs node and git; skipped without node. Run with
`scripts/check-skill-scripts.sh`, or `python3 -m unittest discover -s scripts/tests`.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "plugins",
                                       "umbraco-devkit", "skills", "feature-build", "scripts",
                                       "task-done.mjs"))
RECORD = os.path.join(os.path.dirname(SCRIPT), "review-record.mjs")

PLAN = "docs/plans/thing"
MESSAGE = "feat: Add the thing (T2)\n\nBody.\n\nCo-Authored-By: Bot <bot@example.com>\n"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                          text=True).stdout.strip()


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TaskDoneTests(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "config", "user.email", "t@t")
        self.write("src/Thing.cs", "class Thing { }\n")
        self.write(f"{PLAN}/PLAN.md", "# Plan\n\n- [x] **T1** - first\n- [ ] **T2** - second\n"
                                      "- [ ] **T20** - twentieth\n")
        self.write(f"{PLAN}/BUILD-LOG.md", "# Build log\n\n- **T1** `abc1234` done\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "init")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def write(self, rel, content):
        full = os.path.join(self.repo, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="") as f:
            f.write(content)

    def read(self, rel):
        with open(os.path.join(self.repo, *rel.split("/")), encoding="utf-8", newline="") as f:
            return f.read()

    def review(self, verdict="PASS"):
        return subprocess.run(["node", RECORD, verdict, "--cwd", self.repo], check=True,
                              capture_output=True, text=True).stdout

    def run_script(self, *args, message=MESSAGE, task="T2", review="PASS"):
        if review:
            self.review(review)
        return subprocess.run(["node", SCRIPT, "--cwd", self.repo, "--plan", PLAN, "--task",
                               task, "--verified", "tests green", *args],
                              input=message, capture_output=True, text=True)

    def log(self):
        return git(self.repo, "log", "--format=%s", "-3").splitlines()

    def test_commits_code_then_plan(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.write(f"{PLAN}/screenshots/thing.png", "png")
        p = self.run_script()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.log()[:2], ["docs: Tick T2 in the plan", "feat: Add the thing (T2)"])
        code_files = git(self.repo, "show", "--name-only", "--format=", "HEAD~1").splitlines()
        self.assertEqual(code_files, ["src/Thing.cs"])
        plan_files = git(self.repo, "show", "--name-only", "--format=", "HEAD").splitlines()
        self.assertIn(f"{PLAN}/screenshots/thing.png", plan_files)
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

    def test_ticks_only_the_named_task(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.run_script()
        plan = self.read(f"{PLAN}/PLAN.md")
        self.assertIn("- [x] **T2** - second", plan)
        self.assertIn("- [ ] **T20** - twentieth", plan)

    def test_build_log_line_has_code_sha(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.run_script()
        sha = git(self.repo, "rev-parse", "--short", "HEAD~1")
        self.assertTrue(self.read(f"{PLAN}/BUILD-LOG.md").endswith(f"- **T2** `{sha}` tests green\n"))

    def test_decisions_are_dated(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.run_script("--decision", "Kept X (feature-build, task 2, agent)")
        log = self.read(f"{PLAN}/DECISION-LOG.md")
        self.assertRegex(log, r"^- \*\*\d{2}-\d{2}-\d{4}\*\* Kept X \(feature-build, task 2, agent\)\n$")

    def test_plan_commit_keeps_trailers(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.run_script()
        body = git(self.repo, "log", "-1", "--format=%B")
        self.assertIn("Co-Authored-By: Bot <bot@example.com>", body)

    def test_no_code_change_commits_plan_only(self):
        p = self.run_script()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.log()[:2], ["docs: Tick T2 in the plan", "init"])
        self.assertTrue(self.read(f"{PLAN}/BUILD-LOG.md").endswith("- **T2** tests green\n"))

    def test_unknown_task_stops_before_committing(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        p = self.run_script(task="T9")
        self.assertEqual(p.returncode, 1)
        self.assertIn("Nothing was committed", p.stdout)
        self.assertEqual(self.log()[0], "init")

    def test_ticked_task_stops(self):
        p = self.run_script(task="T1")
        self.assertEqual(p.returncode, 1)
        self.assertIn("already ticked", p.stdout)

    def test_missing_message_is_usage_error(self):
        p = self.run_script(message="")
        self.assertEqual(p.returncode, 2)

    def test_failing_hook_reports_what_is_done(self):
        hook = os.path.join(self.repo, ".git", "hooks", "commit-msg")
        with open(hook, "w", newline="\n") as f:
            f.write("#!/bin/sh\ngrep -q '^docs:' \"$1\" && { echo 'docs commits blocked'; exit 1; }\nexit 0\n")
        os.chmod(hook, 0o755)
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        p = self.run_script()
        self.assertEqual(p.returncode, 1)
        self.assertRegex(p.stdout, r"Already done: code [0-9a-f]+")

    def test_crlf_plan_keeps_line_endings(self):
        self.write(f"{PLAN}/PLAN.md", "# Plan\r\n\r\n- [ ] **T2** - second\r\n")
        git(self.repo, "commit", "-qam", "crlf")
        self.run_script()
        self.assertEqual(self.read(f"{PLAN}/PLAN.md"), "# Plan\r\n\r\n- [x] **T2** - second\r\n")

    # The gate: a recorded PASS for this exact code, and clean pre-review checks.

    def assert_stopped(self, p, reason):
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn(reason, p.stdout)
        self.assertIn("Nothing was committed", p.stdout)
        self.assertEqual(self.log()[0], "init")
        self.assertIn("- [ ] **T2** - second", self.read(f"{PLAN}/PLAN.md"))

    def test_no_review_stops(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.assert_stopped(self.run_script(review=None), "no review is recorded")

    def test_failed_review_stops(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.assert_stopped(self.run_script(review="FAIL"), "is FAIL, not PASS")

    def test_change_after_review_stops_and_names_the_file(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.review()
        self.write("src/Other.cs", "class Other { }\n")
        self.assert_stopped(self.run_script(review=None), "changed since its review: src/Other.cs")

    def test_last_tasks_review_does_not_cover_the_next(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.assertEqual(self.run_script().returncode, 0)
        self.write("src/Thing.cs", "class Thing { int Id; int Age; }\n")
        p = self.run_script(task="T20", review=None)
        self.assertEqual(p.returncode, 1)
        self.assertIn("changed since its review: src/Thing.cs", p.stdout)

    def test_plan_files_may_change_after_review(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.review()
        self.write(f"{PLAN}/screenshots/thing.png", "png")
        p = self.run_script(review=None)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_unreviewed_commits_and_logs_the_reason(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        p = self.run_script("--unreviewed", "user asked to skip it", review=None)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("tests green · Committed without a review: user asked to skip it",
                      self.read(f"{PLAN}/BUILD-LOG.md"))

    def test_check_finding_stops(self):
        self.write("src/Thing.cs", "class Thing { void A() { try { B(); } catch { } } }\n")
        self.assert_stopped(self.run_script(), "[empty-catch]")

    def test_kept_finding_commits_and_is_logged(self):
        self.write("src/Thing.cs", "class Thing { void A() { try { B(); } catch { } } }\n")
        p = self.run_script("--kept", "empty-catch in src/Thing.cs: B only warms a cache")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("Kept empty-catch in src/Thing.cs: B only warms a cache",
                      self.read(f"{PLAN}/BUILD-LOG.md"))

    def test_kept_covers_only_its_own_file(self):
        bad = "class X { void A() { try { B(); } catch { } } }\n"
        self.write("src/Thing.cs", bad)
        self.write("src/Other.cs", bad)
        self.assert_stopped(self.run_script("--kept", "empty-catch in src/Thing.cs: fine"), "src/Other.cs")

    def test_new_files_are_not_a_finding(self):
        self.write("src/New.cs", "class New { }\n")
        p = self.run_script()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_broken_project_check_is_logged_not_a_stop(self):
        self.write(".claude/checks/bad.mjs", "throw new Error('broken check');\n")
        p = self.run_script()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("Pre-review checks couldn't run: broken check", self.read(f"{PLAN}/BUILD-LOG.md"))

    def test_malformed_kept_is_usage_error(self):
        self.assertEqual(self.run_script("--kept", "it is fine").returncode, 2)

    def test_record_stages_nothing_and_is_ignored(self):
        self.write("src/New.cs", "class New { }\n")
        self.assertRegex(self.review(), r"^Recorded PASS for tree [0-9a-f]{7}\.")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "?? src/New.cs")

    def test_record_needs_a_verdict(self):
        p = subprocess.run(["node", RECORD, "--cwd", self.repo], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


CHANGE = "docs/changes/fix-save.md"
CHANGE_TEXT = """# Fix save

## Tasks

- [x] Validate first
- [ ] Return a 400
- [ ] Show the errors

## Decisions

Choices made during the build.

## Log

Demo site: https://localhost:44317

- Task 1: `abc1234`. Repro test fails before, passes after.

"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TaskDoneFileTests(unittest.TestCase):
    """--file mode: one plan file with Tasks, Decisions and Log sections."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "config", "user.email", "t@t")
        self.write("src/Thing.cs", "class Thing { }\n")
        self.write(CHANGE, CHANGE_TEXT)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "init")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    write = TaskDoneTests.write
    read = TaskDoneTests.read
    review = TaskDoneTests.review

    def run_file(self, *args, task="2", message=MESSAGE):
        self.review()
        return subprocess.run(["node", SCRIPT, "--cwd", self.repo, "--file", CHANGE, "--task",
                               task, "--verified", "API returns 400", *args],
                              input=message, capture_output=True, text=True)

    def test_commits_code_then_file_with_screens(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.write("docs/changes/fix-save-screens/errors.png", "png")
        p = self.run_file()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        subjects = git(self.repo, "log", "--format=%s", "-2").splitlines()
        self.assertEqual(subjects, ["docs: Tick task 2 in fix-save.md", "feat: Add the thing (T2)"])
        self.assertEqual(git(self.repo, "show", "--name-only", "--format=", "HEAD~1").splitlines(),
                         ["src/Thing.cs"])
        self.assertIn("docs/changes/fix-save-screens/errors.png",
                      git(self.repo, "show", "--name-only", "--format=", "HEAD").splitlines())
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

    def test_ticks_the_numbered_task_and_logs_in_sections(self):
        self.write("src/Thing.cs", "class Thing { int Id; }\n")
        self.run_file("--decision", "Kept the 500 path (change-build, task 2, agent)")
        sha = git(self.repo, "rev-parse", "--short", "HEAD~1")
        text = self.read(CHANGE)
        self.assertIn("- [x] Return a 400\n- [ ] Show the errors", text)
        self.assertRegex(text, r"Choices made during the build\.\n\n- \d{2}-\d{2}-\d{4}: Kept the 500 path "
                               r"\(change-build, task 2, agent\)\n\n## Log")
        self.assertTrue(text.endswith(
            f"- Task 1: `abc1234`. Repro test fails before, passes after.\n- Task 2: `{sha}`. API returns 400\n"))

    def test_task_number_past_the_list_stops(self):
        p = self.run_file(task="4")
        self.assertEqual(p.returncode, 1)
        self.assertIn("has 3 tasks", p.stdout)

    def test_ticked_task_stops(self):
        p = self.run_file(task="1")
        self.assertEqual(p.returncode, 1)
        self.assertIn("already ticked", p.stdout)

    def test_task_must_be_a_number(self):
        self.assertEqual(self.run_file(task="T2").returncode, 2)

    def test_missing_log_section_is_added(self):
        self.write(CHANGE, "# Fix save\n\n## Tasks\n\n- [ ] Return a 400\n")
        git(self.repo, "commit", "-qam", "short")
        self.run_file(task="1")
        self.assertTrue(self.read(CHANGE).endswith("- [x] Return a 400\n\n## Log\n\n- Task 1: API returns 400\n"))


if __name__ == "__main__":
    unittest.main()
