"""Pending specs for work-items' script (skills/work-items/scripts/work-items.mjs).

Story WI1 in STORIES.md. T2 moves this file to scripts/tests/test_work_items.py, removes
each @PENDING as its spec passes, and adds the contract's work-items cases from
fixtures/work-state-cases.json. Needs node; skipped without it.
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

PENDING = unittest.skip("Pending")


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

    @PENDING
    def test_AC1_an_issues_line_is_read(self):
        got = self.read(section("- Pitches: GitHub issues in `acme/team` labelled `kind/pitch`"))
        self.assertEqual(got["pitches"], {"in": "issues", "repo": "acme/team", "label": "kind/pitch"})

    @PENDING
    def test_AC2_this_repo_becomes_the_repos_own_name(self):
        got = self.read(section("- Follow-ups: GitHub issues in this repo labelled `follow-up`"))
        self.assertEqual(got["followUps"]["repo"], "acme/widgets")

    @PENDING
    def test_AC3_a_files_line_is_read(self):
        got = self.read(section("- Ideas: files in `docs/ideas/`"))
        self.assertEqual(got["ideas"], {"in": "files", "path": "docs/ideas/"})

    @PENDING
    def test_AC4_the_close_line_is_read(self):
        got = self.read(section("- When a feature closes: close its pitch or idea"))
        self.assertEqual(got["whenFeatureCloses"], "close")

    @PENDING
    def test_AC5_part_of_lines_are_found(self):
        got = self.part_of("Summary\n\nPart of acme/team#123\nPart of #7  \n")
        self.assertEqual(got, ["acme/team#123", "acme/widgets#7"])

    @PENDING
    def test_AC10_the_spikes_line_is_read(self):
        got = self.read(section("- Spikes: draft PRs in `acme/team-spikes` labelled `kind/spike`"))
        self.assertEqual(got["spikes"], {"in": "prs", "repo": "acme/team-spikes", "label": "kind/spike"})

    # Sad path and edges

    @PENDING
    def test_AC6_no_section_ideas_come_from_the_old_line(self):
        got = self.read("# Thing\n\nIdeas for later live in: `notes/ideas/`\n")
        self.assertEqual(got["ideas"], {"in": "files", "path": "notes/ideas/"})

    @PENDING
    def test_AC6_no_section_pitches_are_null(self):
        got = self.read("# Thing\n")
        self.assertIsNone(got["pitches"])

    @PENDING
    def test_AC6_no_section_follow_ups_stay_in_chat(self):
        got = self.read("# Thing\n")
        self.assertEqual(got["followUps"], {"in": "chat"})

    @PENDING
    def test_AC6_no_section_sources_are_left_open(self):
        got = self.read("# Thing\n")
        self.assertEqual(got["whenFeatureCloses"], "leave")

    @PENDING
    def test_AC7_hidden_lines_dont_count(self):
        got = self.read("# Thing\n\n## work items\n\n```\n"
                        "- Pitches: GitHub issues in `acme/team` labelled `kind/pitch`\n```\n"
                        "<!-- - Pitches: GitHub issues in `acme/team` labelled `kind/pitch` -->\n")
        self.assertIsNone(got["pitches"])

    @PENDING
    def test_AC7_the_heading_matches_case_aside(self):
        got = self.read("# Thing\n\n## work items\n\n- Ideas: files in `docs/notes/`\n")
        self.assertEqual(got["ideas"]["path"], "docs/notes/")

    @PENDING
    def test_AC8_a_line_off_the_grammar_is_ignored(self):
        got = self.read(section("- Pitches: somewhere on GitHub"))
        self.assertIsNone(got["pitches"])

    @PENDING
    def test_AC8_a_line_off_the_grammar_is_not_an_error(self):
        self.read(section("- Pitches: somewhere on GitHub"))
        self.assertEqual(self.exit_code, 0)

    @PENDING
    def test_AC9_a_part_of_line_with_other_text_doesnt_count(self):
        got = self.part_of("Part of acme/team#123, see also #9\n")
        self.assertEqual(got, [])


if __name__ == "__main__":
    unittest.main()
