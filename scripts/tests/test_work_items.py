"""Tests for work-items' script (skills/work-items/scripts/work-items.mjs).

Reading the Work items setting and the Part of lines, plus the "Work state on GitHub" contract's work_items and part_of
cases (fixtures/work-state-cases.json). Needs node; skipped without it.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "plugins",
                                       "umbraco-devkit", "skills", "work-items", "scripts",
                                       "work-items.mjs"))


class Harness(unittest.TestCase):
    """A throwaway git repo whose origin is acme/widgets, holding the CLAUDE.md under test."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        subprocess.run(["git", "init", "-q", self.dir], check=True)
        subprocess.run(["git", "-C", self.dir, "remote", "add", "origin",
                        "https://github.com/acme/widgets.git"], check=True)

    def read(self, claude_md):
        path = os.path.join(self.dir, "CLAUDE.md")
        with open(path, "w") as f:
            f.write(claude_md)
        out = subprocess.run(["node", SCRIPT, "read", "--claude-md", path], cwd=self.dir,
                             capture_output=True, text=True)
        self.exit_code = out.returncode
        return json.loads(out.stdout or "{}")

    def part_of(self, body):
        out = subprocess.run(["node", SCRIPT, "part-of", "-"], cwd=self.dir, input=body,
                             capture_output=True, text=True)
        return out.stdout.split()


def section(*lines):
    return "# Thing\n\n## Work items\n\n" + "\n".join(lines) + "\n"


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class Feature_WI1_KnowWhereEachKindLives(Harness):

    # Happy path

    def test_AC1_an_issues_line_is_read(self):
        got = self.read(section("- Pitches: GitHub issues in `acme/team` labelled `kind/pitch`"))
        self.assertEqual(got["pitches"], {"in": "issues", "repo": "acme/team", "label": "kind/pitch"})

    def test_AC2_this_repo_becomes_the_repos_own_name(self):
        got = self.read(section("- Follow-ups: GitHub issues in this repo labelled `follow-up`"))
        self.assertEqual(got["followUps"]["repo"], "acme/widgets")

    def test_AC2_this_repo_resolves_for_every_kind_with_or_without_backticks(self):
        for this_repo in ("this repo", "`this repo`"):
            for key, head, label, kind in (("ideas", "Ideas", "idea", "issues"),
                                           ("pitches", "Pitches", "pitch", "issues"),
                                           ("followUps", "Follow-ups", "follow-up", "issues"),
                                           ("spikes", "Spikes", "spike", "prs")):
                noun = "draft PRs" if key == "spikes" else "GitHub issues"
                with self.subTest(this_repo=this_repo, kind=key):
                    got = self.read(section(f"- {head}: {noun} in {this_repo} labelled `{label}`"))
                    self.assertEqual(got[key], {"in": kind, "repo": "acme/widgets", "label": label})

    def test_AC8_a_half_backticked_this_repo_is_ignored(self):
        for bad in ("`this repo", "this repo`"):
            with self.subTest(bad=bad):
                got = self.read(section(f"- Follow-ups: GitHub issues in {bad} labelled `follow-up`",
                                        f"- Spikes: draft PRs in {bad} labelled `spike`"))
                self.assertEqual(got["followUps"], {"in": "chat"})
                self.assertIsNone(got["spikes"])

    def test_AC3_a_files_line_is_read(self):
        got = self.read(section("- Ideas: files in `docs/ideas/`"))
        self.assertEqual(got["ideas"], {"in": "files", "path": "docs/ideas/"})

    def test_AC4_the_close_line_is_read(self):
        got = self.read(section("- When a feature closes: close its pitch or idea"))
        self.assertEqual(got["whenFeatureCloses"], "close")

    def test_AC5_part_of_lines_are_found(self):
        got = self.part_of("Summary\n\nPart of acme/team#123\nPart of #7  \n")
        self.assertEqual(got, ["acme/team#123", "acme/widgets#7"])

    def test_AC10_the_spikes_line_is_read(self):
        got = self.read(section("- Spikes: draft PRs in `acme/team-spikes` labelled `kind/spike`"))
        self.assertEqual(got["spikes"], {"in": "prs", "repo": "acme/team-spikes", "label": "kind/spike"})

    def test_AC11_a_pitches_files_line_is_read(self):
        got = self.read(section("- Pitches: files in `docs/pitches/`"))
        self.assertEqual(got["pitches"], {"in": "files", "path": "docs/pitches/"})

    def test_AC11_a_pitches_chat_line_is_read(self):
        got = self.read(section("- Pitches: in chat only"))
        self.assertEqual(got["pitches"], {"in": "chat"})

    def test_AC11_an_ideas_chat_line_is_read(self):
        got = self.read(section("- Ideas: in chat only"))
        self.assertEqual(got["ideas"], {"in": "chat"})

    def test_AC11_a_follow_ups_files_line_is_read(self):
        got = self.read(section("- Follow-ups: files in `docs/follow-ups/`"))
        self.assertEqual(got["followUps"], {"in": "files", "path": "docs/follow-ups/"})

    def test_AC11_spikes_reject_a_files_line(self):
        got = self.read(section("- Spikes: files in `docs/spikes/`"))
        self.assertIsNone(got["spikes"])

    def test_AC11_spikes_reject_a_chat_line(self):
        got = self.read(section("- Spikes: in chat only"))
        self.assertIsNone(got["spikes"])

    # Sad path and edges

    def test_AC6_no_section_ideas_come_from_the_old_line(self):
        got = self.read("# Thing\n\nIdeas for later live in: `notes/ideas/`\n")
        self.assertEqual(got["ideas"], {"in": "files", "path": "notes/ideas/"})

    def test_AC6_no_section_pitches_are_null(self):
        got = self.read("# Thing\n")
        self.assertIsNone(got["pitches"])

    def test_AC6_no_section_follow_ups_stay_in_chat(self):
        got = self.read("# Thing\n")
        self.assertEqual(got["followUps"], {"in": "chat"})

    def test_AC6_no_section_sources_are_left_open(self):
        got = self.read("# Thing\n")
        self.assertEqual(got["whenFeatureCloses"], "leave")

    def test_AC7_hidden_lines_dont_count(self):
        got = self.read("# Thing\n\n## work items\n\n```\n"
                        "- Pitches: GitHub issues in `acme/team` labelled `kind/pitch`\n```\n"
                        "<!-- - Pitches: GitHub issues in `acme/team` labelled `kind/pitch` -->\n")
        self.assertIsNone(got["pitches"])

    def test_AC7_the_heading_matches_case_aside(self):
        got = self.read("# Thing\n\n## work items\n\n- Ideas: files in `docs/notes/`\n")
        self.assertEqual(got["ideas"]["path"], "docs/notes/")

    def test_AC8_a_line_off_the_grammar_is_ignored(self):
        got = self.read(section("- Pitches: somewhere on GitHub"))
        self.assertIsNone(got["pitches"])

    def test_AC8_a_line_off_the_grammar_is_not_an_error(self):
        self.read(section("- Pitches: somewhere on GitHub"))
        self.assertEqual(self.exit_code, 0)

    def test_AC9_a_part_of_line_with_other_text_doesnt_count(self):
        got = self.part_of("Part of acme/team#123, see also #9\n")
        self.assertEqual(got, [])


CASES = os.path.join(os.path.dirname(__file__), "fixtures", "work-state-cases.json")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ContractCaseTests(Harness):
    """Runs the contract's work_items and part_of cases, copied from the revision named in the
    fixture's `source`, through the script."""

    def set_origin(self, repo):
        subprocess.run(["git", "-C", self.dir, "remote", "set-url", "origin",
                        f"https://github.com/{repo}.git"], check=True)

    def load(self, key):
        with open(CASES, encoding="utf-8") as f:
            return json.load(f)[key]

    def test_work_items_cases(self):
        for case in self.load("work_items"):
            with self.subTest(case["name"]):
                self.set_origin(case["repo"])
                got = self.read(case["claude_md"])
                self.assertEqual(self.exit_code, 0)
                for key, want in case["expect"].items():
                    self.assertEqual(got[key], want)

    def test_part_of_cases(self):
        for case in self.load("part_of"):
            with self.subTest(case["name"]):
                self.set_origin(case["repo"])
                self.assertEqual(self.part_of(case["body"]), case["expect"])


if __name__ == "__main__":
    unittest.main()
