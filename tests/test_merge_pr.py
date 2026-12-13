"""Unit and headless UI tests for merging a PR (UC4 / R4)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# The repo root and src/, so tests.helpers and prland can be imported.
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from prland import history, merge
from prland.checks import Check
from prland.gh import user_message
from prland.pull_requests import PullRequest
from tests.helpers import (
    HEAD_MODIFIED,
    OFFLINE,
    OPEN_PRS,
    REPO,
    AppTest,
    check_run,
    pr_row,
)

MERGE_24 = ("pr", "merge", "24", "--merge", "--match-head-commit", "sha24")
QUESTION_24 = "Merge PR #24 (Passing checks)? (yes/no)"


def make_pr(
    number=25,
    title="Sprint1 view pr details",
    status="pass",
    state="OPEN",
    is_draft=False,
    head_oid="abc123",
):
    check_map = {
        "pass": [Check("CI", "pass")],
        "fail": [Check("CI", "fail")],
        "pending": [Check("CI", "pending")],
        "none": [],
    }
    return PullRequest(
        number=number,
        title=title,
        url=f"https://github.com/org/repo/pull/{number}",
        author="musyaree",
        head="sprint1-view-pr-details",
        base="main",
        review="Approved",
        checks=check_map[status],
        head_oid=head_oid,
        state=state,
        is_draft=is_draft,
    )


class TestMergeUnit(unittest.TestCase):
    def test_check_mergeable(self):
        self.assertIsNone(merge.check_mergeable(make_pr(status="pass")))
        self.assertEqual(merge.check_mergeable(make_pr(status="fail")), "Cannot merge PR 25: checks failed")
        self.assertEqual(merge.check_mergeable(make_pr(status="pending")), "Cannot merge PR 25: checks are still running")
        self.assertEqual(merge.check_mergeable(make_pr(status="none")), "Cannot merge PR 25: no checks have passed")
        self.assertEqual(merge.check_mergeable(make_pr(is_draft=True)), "Cannot merge PR 25: PR is a draft")
        self.assertEqual(merge.check_mergeable(make_pr(state="MERGED")), "PR 25 is already merged")
        self.assertEqual(merge.check_mergeable(make_pr(state="CLOSED")), "PR 25 is closed")

    def test_user_message_head_modified(self):
        self.assertEqual(
            user_message("Head branch was modified. Update and try again."),
            "PR changed since it was checked. Run merge again",
        )

    def test_damaged_history_file(self):
        pr = make_pr()
        for raw in ("{broken", "{}"):
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as tmp:
                hist_file = Path(tmp) / "history.json"
                hist_file.write_text(raw, encoding="utf-8")
                with self.assertRaises(OSError) as ctx:
                    history.record_action("merge", pr, "org/repo", path=hist_file)
                self.assertEqual(ctx.exception.strerror, "Cannot read the history file")
                self.assertEqual(hist_file.read_text(encoding="utf-8"), raw)
                with (
                    patch("prland.pull_requests.get_pr", return_value=pr),
                    patch("prland.merge.run_gh_text", return_value=""),
                ):
                    result = merge.merge_pr(pr, repo="org/repo", history_path=hist_file)
                self.assertEqual(result, "Merged PR 25 (could not save history: Cannot read the history file)")


class TestMergePR(AppTest):
    def saved(self):
        return json.loads(self.history_file.read_text(encoding="utf-8"))

    async def test_t44_merge_by_number(self):
        async with self.app():
            await self.type("merge 24")
            self.assertEqual(self.answer(), QUESTION_24)
            await self.type("yes")
            self.assertEqual(self.answer(), "Merged PR 24")
            self.assertEqual(self.gh_calls("pr", "merge"), [MERGE_24])
            self.assertNotIn("#24", [row[0] for row in self.rows()])  # the list was refreshed
            [entry] = self.saved()
            self.assertEqual(
                (entry["action"], entry["repo"], entry["pr_number"], entry["branch"]),
                ("merge", REPO, 24, "branch-24"),
            )

    async def test_t45_merge_chosen_pr(self):
        async with self.app():
            await self.pilot.press("down", "down", "down")  # from #28 to #24
            await self.type("merge")
            self.assertEqual(self.answer(), QUESTION_24)

    async def test_t46_merge_from_details(self):
        async with self.app():
            await self.type("view 24")
            await self.type("merge")
            self.assertEqual(self.answer(), QUESTION_24)
            await self.type("yes")
            self.assertEqual(self.answer(), "Merged PR 24")
            self.assertTrue(self.table.display)  # back on the list

    async def test_t47_cancel(self):
        async with self.app():
            for reply in ("no", "y", ""):
                with self.subTest(reply=reply):
                    await self.type("merge 24")
                    self.assertEqual(self.answer(), QUESTION_24)
                    await self.type(reply)
                    self.assertEqual(self.answer(), "Merge cancelled")
            await self.type("merge 24")
            self.assertEqual(self.answer(), QUESTION_24)
            await self.pilot.press("escape")
            await self.settle()
            self.assertEqual(self.answer(), "Merge cancelled")
            self.assertEqual(self.gh_calls("pr", "merge"), [])
            self.assertFalse(self.history_file.exists())

    async def test_t48_not_a_number(self):
        async with self.app():
            for command in ("merge abc", "merge 0", "merge 1 2", "merge ²"):
                with self.subTest(command=command):
                    self.screen.answer("")
                    await self.type(command)
                    self.assertEqual(self.answer(), "Please enter a PR number")
        async with self.app(open_prs=[]):
            await self.type("merge")
            self.assertEqual(self.answer(), "Please enter a PR number")

    async def test_t49_pr_not_found(self):
        async with self.app():
            await self.type("merge 999999")
            self.assertEqual(self.answer(), "PR 999999 not found")

    async def test_t50_already_merged_or_closed(self):
        async with self.app():
            await self.type("merge 25")
            self.assertEqual(self.answer(), "PR 25 is already merged")
            await self.type("merge 22")
            self.assertEqual(self.answer(), "PR 22 is closed")

    async def test_t51_draft(self):
        async with self.app(open_prs=[*OPEN_PRS, pr_row(21, "A draft", draft=True)]):
            await self.type("merge 21")
            self.assertEqual(self.answer(), "Cannot merge PR 21: PR is a draft")

    async def test_t52_checks_not_passed(self):
        async with self.app():
            for number, reason in (
                (23, "checks failed"),
                (28, "checks failed"),  # a stale check counts as failed
                (26, "checks are still running"),
                (27, "no checks have passed"),
            ):
                with self.subTest(number=number):
                    await self.type(f"merge {number}")
                    self.assertEqual(self.answer(), f"Cannot merge PR {number}: {reason}")
            self.assertEqual(self.gh_calls("pr", "merge"), [])

    async def test_t53_pr_changed_before_yes(self):
        async with self.app():
            await self.type("merge 24")
            self.gh.find(24)["headRefOid"] = "sha24-new"  # someone pushed while the question was shown
            await self.type("yes")
            self.assertEqual(self.answer(), "PR 24 changed since it was checked. Run merge again")
            self.assertEqual(self.gh_calls("pr", "merge"), [])

    async def test_t54_github_refuses_changed_pr(self):
        # The commit is pushed after the app checked the PR again, but before GitHub merges it.
        async with self.app(errors={("pr", "merge"): HEAD_MODIFIED}):
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(), "PR 24 changed since it was checked. Run merge again")
            self.assertFalse(self.history_file.exists())

    async def test_t55_offline(self):
        async with self.app(errors={("pr", "merge"): OFFLINE}):
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(), "Cannot connect to GitHub")
            self.assertEqual(self.gh_calls("pr", "merge"), [MERGE_24])  # the merge itself failed
            self.assertFalse(self.history_file.exists())

    async def test_t56_history_cannot_be_saved(self):
        async with self.app():
            self.history_file.write_text("{broken", encoding="utf-8")
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(), "Merged PR 24 (could not save history: Cannot read the history file)")
            self.assertEqual(self.history_file.read_text(encoding="utf-8"), "{broken")

    async def test_t57_offer_clean_up_after_merge(self):
        async with self.app():
            self.git.branches["branch-24"] = "sha24"
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(), "Merged PR 24\nDelete branch branch-24? (yes/no)")
            await self.type("no")
            self.assertEqual(self.answer(), "Clean up cancelled")
            self.assertEqual([call for call in self.git.calls if call[0] == "branch"], [])

    async def test_t58_pr_merged_or_failed_before_yes(self):
        for change, reason in (
            ({"state": "MERGED"}, "PR 24 is already merged"),  # someone else merged it
            ({"statusCheckRollup": [check_run("FAILURE")]}, "Cannot merge PR 24: checks failed"),
        ):
            with self.subTest(reason=reason):
                async with self.app():
                    await self.type("merge 24")
                    self.gh.find(24).update(change)
                    await self.type("yes")
                    self.assertEqual(self.answer(), reason)
                    self.assertEqual(self.gh_calls("pr", "merge"), [])

    async def test_t59_merge_the_last_open_pr(self):
        async with self.app(open_prs=[pr for pr in OPEN_PRS if pr["number"] == 24]):
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(), f"Merged PR 24\nNo open pull requests in {REPO}")

    async def test_t60_clean_up_not_possible_after_merge(self):
        async with self.app():
            self.git.branches["branch-24"] = "sha-local"  # a commit that was never pushed
            await self.type("merge 24")
            await self.type("yes")
            self.assertEqual(self.answer(),
                             "Merged PR 24\nBranch branch-24 has commits that are not in PR 24. Nothing deleted")


if __name__ == "__main__":
    unittest.main()
