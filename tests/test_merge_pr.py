"""Unit and headless UI tests for merging a PR (UC4 / R4)."""
import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from textual.widgets import Input, Static

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prland import history, merge
from prland.checks import Check
from prland.cleanup import NothingToCleanUp
from prland.gh import user_message
from prland.pull_requests import PullRequest
from prland.ui.app import PRLandApp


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


class TestMergeUI(unittest.IsolatedAsyncioTestCase):
    async def test_merge_flows(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist_file = Path(tmp) / "history.json"
            pr_pass = make_pr(25, "Sprint1 view pr details", "pass", "OPEN", False, "sha111")
            gh_calls = []

            def fake_run_gh_text(*args):
                gh_calls.append(args)
                return ""

            with (
                patch("prland.history.HISTORY_PATH", hist_file),
                patch("prland.pull_requests.list_open", return_value=[pr_pass]),
                patch("prland.pull_requests.repo_name", return_value="2627-Gasal-KPPL/kpplb_group25_prLand"),
                patch("prland.pull_requests.get_pr", return_value=pr_pass),
                patch("prland.merge.run_gh_text", side_effect=fake_run_gh_text),
                patch("prland.cleanup.plan_cleanup", side_effect=NothingToCleanUp("Nothing to clean up for PR 25")),
            ):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    # Happy path: merge 25 -> prompt -> yes -> Merged PR 25 + history written
                    await submit(pilot, screen, "merge 25")
                    self.assertEqual(
                        str(answer.content),
                        "Merge PR #25 (Sprint1 view pr details)? (yes/no)",
                    )
                    await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "Merged PR 25")
                    self.assertEqual(
                        gh_calls,
                        [("pr", "merge", "25", "--merge", "--match-head-commit", "sha111")],
                    )
                    entries = json.loads(hist_file.read_text(encoding="utf-8"))
                    self.assertEqual(len(entries), 1)
                    self.assertEqual(entries[0]["action"], "merge")
                    self.assertEqual(entries[0]["pr_number"], 25)
                    self.assertEqual(entries[0]["branch"], "sprint1-view-pr-details")
                    self.assertEqual(entries[0]["repo"], "2627-Gasal-KPPL/kpplb_group25_prLand")

                    # Cancel path: merge 25 -> no -> Merge cancelled
                    gh_calls.clear()
                    await submit(pilot, screen, "merge 25")
                    await submit(pilot, screen, "no")
                    self.assertEqual(str(answer.content), "Merge cancelled")
                    self.assertEqual(gh_calls, [])
                    self.assertEqual(len(json.loads(hist_file.read_text(encoding="utf-8"))), 1)

                    # Changed-since-checked path
                    pr_changed = make_pr(25, "Sprint1 view pr details", "pass", "OPEN", False, "sha222")
                    with patch("prland.pull_requests.get_pr", side_effect=[pr_pass, pr_changed]):
                        await submit(pilot, screen, "merge 25")
                        await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "PR 25 changed since it was checked. Run merge again")
                    self.assertEqual(gh_calls, [])

                    # Refusal paths in UI
                    for bad_pr, expected in [
                        (make_pr(status="fail"), "Cannot merge PR 25: checks failed"),
                        (make_pr(status="pending"), "Cannot merge PR 25: checks are still running"),
                        (make_pr(status="none"), "Cannot merge PR 25: no checks have passed"),
                        (make_pr(is_draft=True), "Cannot merge PR 25: PR is a draft"),
                        (make_pr(state="MERGED"), "PR 25 is already merged"),
                        (make_pr(state="CLOSED"), "PR 25 is closed"),
                    ]:
                        with patch("prland.pull_requests.get_pr", return_value=bad_pr):
                            await submit(pilot, screen, "merge 25")
                        self.assertEqual(str(answer.content), expected)

                    # Invalid inputs
                    for bad in ("merge abc", "merge ²", "merge 0"):
                        await submit(pilot, screen, bad)
                        self.assertEqual(str(answer.content), "Please enter a PR number")
                    with patch("prland.pull_requests.list_open", return_value=[]):
                        await submit(pilot, screen, "list")
                    await submit(pilot, screen, "merge")
                    self.assertEqual(str(answer.content), "Please enter a PR number")


if __name__ == "__main__":
    unittest.main()
