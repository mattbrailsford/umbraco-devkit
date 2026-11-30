"""Tests for feature-build's task-done script (skills/feature-build/scripts/task-done.mjs).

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

    def run_script(self, *args, message=MESSAGE, task="T2"):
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

    def run_file(self, *args, task="2", message=MESSAGE):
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
