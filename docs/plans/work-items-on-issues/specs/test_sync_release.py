"""Pending specs for issue-labels' `sync-release` command.

Story WI7 in STORIES.md, plus rule R18 from SPEC.md. T13 moves these into
scripts/tests/test_issue_labels.py, as a class on its existing Harness, extends its fake
`gh` to answer for tags, the compare between two tags, a PR's closing issues and an issue's
comments, and removes each @PENDING as its spec passes. AC3 (the Action runs on a tag) is
proved by T15's wire task, not here.

`release(tags, prs, issues, tag, release_tags_line)` is the helper T13 adds: it writes
CLAUDE.md with the given `Release tags` line, fills the fake's state, runs
`issue-labels.mjs sync-release <tag>`, and returns the script's output.
`posted()` returns the comments the fake recorded, as (issue, body) pairs.
"""
import unittest

PENDING = unittest.skip("Pending")

AFTER = "- Release tags: v{version}, after deploy"
BEFORE = "- Release tags: v{version}, before deploy"
TAGS = ["v18.1.0", "v18.2.0"]
PRS = {"acme/pkg#50": {"state": "MERGED", "closes": ["acme/pkg#30"], "inRelease": "v18.2.0"}}
CLOSED = {"acme/pkg#30": {"state": "CLOSED", "labels": [], "comments": []}}


class Feature_WI7_TellFixedIssuesWhichRelease:  # T13: base on Harness from test_issue_labels.py

    # Happy path

    @PENDING
    def test_AC1_a_closed_fixed_issue_gets_the_released_comment(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [("acme/pkg#30", "Released in 18.2.0.\n\n<!-- released: 18.2.0 -->")])

    @PENDING
    def test_AC2_a_tag_made_before_deploy_says_releasing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", BEFORE)
        self.assertTrue(self.posted()[0][1].startswith("Releasing in 18.2.0."))

    # Sad path and edges

    @PENDING
    def test_AC4_a_second_run_posts_nothing(self):
        marked = {"acme/pkg#30": {"state": "CLOSED", "labels": [],
                                  "comments": ["Released in 18.2.0.\n\n<!-- released: 18.2.0 -->"]}}
        self.release(TAGS, PRS, marked, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    @PENDING
    def test_AC5_an_open_fixed_issue_gets_no_comment(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertEqual(self.posted(), [])

    @PENDING
    def test_AC5_an_open_fixed_issue_keeps_its_labels(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertEqual(self.writes(), [])

    @PENDING
    def test_AC5_an_open_fixed_issue_is_listed_as_skipped(self):
        prs = {"acme/pkg#51": {"state": "MERGED", "closes": ["acme/pkg#31"], "inRelease": "v18.2.0"}}
        held = {"acme/pkg#31": {"state": "OPEN", "labels": ["state/in-progress"], "comments": []}}
        out = self.release(TAGS, prs, held, "v18.2.0", AFTER)
        self.assertIn("acme/pkg#31", out)

    @PENDING
    def test_R18_a_tag_off_the_pattern_does_nothing(self):
        self.release(TAGS + ["nightly-42"], PRS, CLOSED, "nightly-42", AFTER)
        self.assertEqual(self.posted(), [])

    @PENDING
    def test_R18_a_tag_off_the_pattern_says_why(self):
        out = self.release(TAGS + ["nightly-42"], PRS, CLOSED, "nightly-42", AFTER)
        self.assertIn("doesn't match", out)

    @PENDING
    def test_R18_no_release_tags_line_does_nothing(self):
        self.release(TAGS, PRS, CLOSED, "v18.2.0", "")
        self.assertEqual(self.posted(), [])
