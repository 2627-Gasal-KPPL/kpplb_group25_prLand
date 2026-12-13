"""Headless UI tests for viewing action history (UC6 / R6)."""
import asyncio
import json
import sys
import tempfile
import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from rich.console import Console
from textual.widgets import DataTable, Input, Static

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prland.gh import GhError
from prland.ui.app import PRLandApp
from prland.ui.history_view import HistoryView

REPO = "2627-Gasal-KPPL/kpplb_group25_prLand"


def expected_local(timestamp):
    return datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")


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


class TestHistoryUI(unittest.IsolatedAsyncioTestCase):
    @contextmanager
    def run_history_app(self, hist_file, repo_name=REPO):
        with (
            patch("prland.history.HISTORY_PATH", hist_file),
            patch("prland.pull_requests.list_open", return_value=[]),
            patch("prland.pull_requests.repo_name", side_effect=repo_name)
            if callable(repo_name) or isinstance(repo_name, Exception)
            else patch("prland.pull_requests.repo_name", return_value=repo_name),
        ):
            yield

    async def test_history_shows_repo_entries_newest_first_and_esc_returns(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist_file = Path(tmp) / "history.json"
            entries = [
                {
                    "action": "merge",
                    "repo": REPO,
                    "pr_number": 25,
                    "title": "Sprint1 view pr details",
                    "branch": "sprint1-view-pr-details",
                    "timestamp": "2026-12-08T14:00:00Z",
                },
                {
                    "action": "cleanup",
                    "repo": REPO,
                    "pr_number": 25,
                    "title": "Sprint1 view pr details",
                    "branch": "sprint1-view-pr-details",
                    "timestamp": "2026-12-08T14:05:00Z",
                },
                {
                    "action": "merge",
                    "repo": "other/repo",
                    "pr_number": 99,
                    "title": "Other repo PR",
                    "branch": "other",
                    "timestamp": "2026-12-09T10:00:00Z",
                },
            ]
            hist_file.write_text(json.dumps(entries), encoding="utf-8")

            with self.run_history_app(hist_file):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)
                    history_view = screen.query_one(HistoryView)
                    table = screen.query_one(DataTable)

                    await submit(pilot, screen, "history")
                    self.assertTrue(history_view.display)
                    self.assertFalse(table.display)
                    self.assertEqual(str(answer.content), "")

                    console = Console(width=120)
                    with console.capture() as capture:
                        console.print(history_view.query_one(Static).content)
                    rendered = capture.get()
                    t_merge = expected_local("2026-12-08T14:00:00Z")
                    t_clean = expected_local("2026-12-08T14:05:00Z")
                    self.assertIn(t_clean, rendered)
                    self.assertIn("Cleaned up", rendered)
                    self.assertIn(t_merge, rendered)
                    self.assertIn("Merged", rendered)
                    self.assertIn("#25", rendered)
                    self.assertNotIn("Other repo PR", rendered)
                    self.assertLess(rendered.index("Cleaned up"), rendered.index("Merged"))

                    # view without a number while history is shown -> Please enter a PR number
                    await submit(pilot, screen, "view")
                    self.assertEqual(str(answer.content), "Please enter a PR number")

                    # Esc returns to the list
                    await pilot.press("escape")
                    await pilot.pause(0.05)
                    await wait_workers(screen)
                    self.assertFalse(history_view.display)

    async def test_history_empty_and_damaged_and_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist_file = Path(tmp) / "history.json"
            with self.run_history_app(hist_file):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    # Missing history file
                    await submit(pilot, screen, "history")
                    self.assertEqual(str(answer.content), "No merges or clean-ups yet")

                    # Only other repo entries
                    hist_file.write_text(json.dumps([{
                        "action": "merge",
                        "repo": "other/repo",
                        "pr_number": 1,
                        "title": "Other",
                        "branch": "b",
                        "timestamp": "2026-12-08T14:00:00Z",
                    }]), encoding="utf-8")
                    await submit(pilot, screen, "history")
                    self.assertEqual(str(answer.content), "No merges or clean-ups yet")

                    # Damaged files: invalid JSON, non-list JSON, missing fields, bad timestamp
                    bad_payloads = [
                        "{broken",
                        "{}",
                        json.dumps([{"action": "merge", "repo": REPO}]),
                        json.dumps([{
                            "action": "merge",
                            "repo": REPO,
                            "pr_number": 1,
                            "title": "T",
                            "branch": "b",
                            "timestamp": "not-a-time",
                        }]),
                    ]
                    for raw in bad_payloads:
                        hist_file.write_text(raw, encoding="utf-8")
                        await submit(pilot, screen, "history")
                        self.assertEqual(str(answer.content), "Cannot read the history file")

                    # App keeps running after damaged file
                    await submit(pilot, screen, "list")
                    self.assertEqual(str(answer.content), f"No open pull requests in {REPO}")

            # Offline
            with self.run_history_app(hist_file, repo_name=GhError("Cannot connect to GitHub")):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)
                    await submit(pilot, screen, "history")
                    self.assertEqual(str(answer.content), "Cannot connect to GitHub")


if __name__ == "__main__":
    unittest.main()
