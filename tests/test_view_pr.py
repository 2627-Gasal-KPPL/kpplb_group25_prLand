"""Headless UI tests for viewing a PR (UC2 / R2)."""
import asyncio
import sys
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from rich.console import Console
from textual.widgets import DataTable, Input, Static

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prland.checks import Check
from prland.gh import GhError, user_message
from prland.pull_requests import PullRequest
from prland.ui.app import PRLandApp
from prland.ui.pr_details import PRDetails


def render_static(widget):
    buf = StringIO()
    Console(file=buf, width=120, no_color=True).print(widget.content)
    return buf.getvalue().strip()


async def wait_workers(screen):
    for _ in range(50):
        if not any(worker.is_running for worker in screen.workers):
            return
        await asyncio.sleep(0.02)


async def submit(pilot, screen, text):
    command_input = screen.query_one(Input)
    command_input.value = text
    await pilot.press("enter")
    await pilot.pause(0.05)
    await wait_workers(screen)


class TestViewPR(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.pr23 = PullRequest(
            number=23,
            title="docs: add sprint 1 use cases and diagram",
            url="https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/23",
            author="musyaree",
            head="docs/sprint-1-use-cases",
            base="main",
            review="Approved",
            checks=[Check("GitGuardian Security Checks", "pass")],
        )
        self.pr22 = PullRequest(
            number=22,
            title="feat: Add Sprint 1 requirements for R1-R3",
            url="https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/22",
            author="wistarabanyukayana",
            head="sprint1-requirements",
            base="main",
            review="Approved",
            checks=[Check("GitGuardian Security Checks", "pass")],
        )
        self.pr_no_checks = PullRequest(
            number=99,
            title="Test no checks",
            url="https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/99",
            author="wistarabanyukayana",
            head="feat/no-checks",
            base="main",
            review="No review needed",
            checks=[],
        )
        self.pr_many_checks = PullRequest(
            number=50,
            title="Test many checks",
            url="https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/50",
            author="musyaree",
            head="feat/many-checks",
            base="main",
            review="Approved",
            checks=[Check(f"Check {i}", "pass") for i in range(60)],
        )

    def _fake_get_pr(self, number):
        prs = {22: self.pr22, 23: self.pr23, 50: self.pr_many_checks, 99: self.pr_no_checks}
        if number in prs:
            return prs[number]
        raise GhError(user_message(f"Could not resolve to a PullRequest with the number of {number}."))

    async def test_view_pr_cases(self):
        with (
            patch("prland.pull_requests.list_open", return_value=[self.pr23]),
            patch("prland.pull_requests.repo_name", return_value="2627-Gasal-KPPL/kpplb_group25_prLand"),
            patch("prland.pull_requests.get_pr", side_effect=self._fake_get_pr),
        ):
            app = PRLandApp()
            async with app.run_test() as pilot:
                await pilot.pause(0.1)
                screen = app.screen
                await wait_workers(screen)

                details = screen.query_one(PRDetails)
                answer = screen.query_one("#answer", Static)
                table = screen.query_one(DataTable)

                # T1: view <number>
                await submit(pilot, screen, "view 23")
                out = render_static(details.query_one(Static))
                self.assertTrue(details.display)
                self.assertIn("PR #23: docs: add sprint 1 use cases and diagram", out)
                self.assertIn("Author: musyaree", out)
                self.assertIn("Branch: docs/sprint-1-use-cases → main", out)
                self.assertIn("Review: Approved", out)
                self.assertIn("GitGuardian Security Checks", out)

                # T2: view #<number> (merged PR)
                await submit(pilot, screen, "view #22")
                out22 = render_static(details.query_one(Static))
                self.assertTrue(details.display)
                self.assertIn("PR #22: feat: Add Sprint 1 requirements for R1-R3", out22)

                # T4a: scroll and Esc back to list
                await submit(pilot, screen, "view 50")
                self.assertGreater(details.max_scroll_y, 0)
                await pilot.press("down")
                await pilot.pause(0.05)
                self.assertEqual(details.scroll_y, 1)
                await pilot.press("escape")
                await pilot.pause(0.05)
                await wait_workers(screen)
                self.assertFalse(details.display)
                self.assertTrue(table.display)

                # T3: view chosen PR from list
                await submit(pilot, screen, "view")
                out_chosen = render_static(details.query_one(Static))
                self.assertTrue(details.display)
                self.assertIn("PR #23:", out_chosen)

                # T4b: list command returns to list
                await submit(pilot, screen, "list")
                self.assertFalse(details.display)

                # T5: PR with no checks
                await submit(pilot, screen, "view 99")
                out_no_checks = render_static(details.query_one(Static))
                self.assertIn("No checks", out_no_checks)

                # T6 & T7: wrong inputs including unicode digit ²
                for bad in ("view abc", "view ²", "view 0", "view 1 2"):
                    await submit(pilot, screen, bad)
                    self.assertEqual(str(answer.content), "Please enter a PR number")

                # T8: view with empty list
                with patch("prland.pull_requests.list_open", return_value=[]):
                    await submit(pilot, screen, "list")
                await submit(pilot, screen, "view")
                self.assertEqual(str(answer.content), "Please enter a PR number")

                # T9: PR not found
                await submit(pilot, screen, "view 999999")
                self.assertEqual(str(answer.content), "PR 999999 not found")

                # T10: offline error
                offline = GhError(user_message("error connecting to api.github.com"))
                with patch("prland.pull_requests.get_pr", side_effect=offline):
                    await submit(pilot, screen, "view 23")
                self.assertEqual(str(answer.content), "Cannot connect to GitHub")


if __name__ == "__main__":
    unittest.main()
