"""Headless tests for the list of PRs (UC1 / R1)."""
import sys
import unittest
from pathlib import Path

# The repo root, so tests.helpers can be imported.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.helpers import NOT_A_REPO, OFFLINE, REPO, AppTest, pr_row


class TestListPRs(AppTest):
    async def test_t11_list_shows_number_title_and_checks(self):
        async with self.app():
            self.assertEqual(self.rows(), [
                ["#28", "Stale check", "fail"],
                ["#27", "No checks", "none"],
                ["#26", "Check still running", "pending"],
                ["#24", "Passing checks", "pass"],
                ["#23", "One failing check", "fail"],
            ])
            list_call = self.gh_calls("pr", "list")[0]
            self.assertEqual(list_call[list_call.index("--state") + 1], "open")

    async def test_t12_list_gets_the_prs_again(self):
        async with self.app():
            self.gh.open_prs.insert(0, pr_row(29, "New PR"))
            await self.type("list")
            self.assertEqual(self.rows()[0], ["#29", "New PR", "none"])
            self.assertEqual(self.table.row_count, 6)

    async def test_t13_no_open_prs(self):
        async with self.app(open_prs=[]):
            self.assertEqual(self.answer(), f"No open pull requests in {REPO}")
            self.assertFalse(self.table.display)
            self.assert_command_line_at_bottom()

    async def test_t14_not_a_git_repository(self):
        async with self.app(error=NOT_A_REPO):
            self.assertEqual(self.answer(), "This folder is not a Git repository")
            self.assert_command_line_at_bottom()

    async def test_t15_offline(self):
        async with self.app(error=OFFLINE):
            self.assertEqual(self.answer(), "Cannot connect to GitHub")
            self.assert_command_line_at_bottom()

    async def test_t16_unknown_command(self):
        # Imported here: src/ is only on the path once tests.helpers has run.
        from prland.commands import USAGE

        async with self.app():
            await self.type("foo")
            self.assertEqual(self.answer(), f"Unknown command. Commands: {', '.join(USAGE.values())}")

    async def test_t25_gh_times_out(self):
        async with self.app(timeout=True):
            self.assertEqual(self.answer(), "Cannot connect to GitHub")
            self.assert_command_line_at_bottom()

    async def test_t26_offline_after_an_empty_list(self):
        async with self.app(open_prs=[], errors={("repo", "view"): OFFLINE}):
            self.assertEqual(self.answer(), "Cannot connect to GitHub")


if __name__ == "__main__":
    unittest.main()
