"""Headless tests for opening a PR in the browser (UC3 / R3)."""
import sys
import unittest
from pathlib import Path

# The repo root, so tests.helpers can be imported.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.helpers import OFFLINE, AppTest, url_of


class TestOpenPR(AppTest):
    async def test_t17_open_by_number(self):
        async with self.app():
            await self.type("open 24")
            self.assertEqual(self.browser.opened, [url_of(24)])
            self.assertEqual(self.answer(), "Opened PR 24 in the browser")
            self.assertEqual(self.gh_calls("pr", "view"), [])  # the URL comes from the list

    async def test_t18_open_chosen_pr(self):
        async with self.app():
            await self.pilot.press("down")  # from #28 to #27
            await self.type("open")
            self.assertEqual(self.browser.opened, [url_of(27)])
            self.assertEqual(self.answer(), "Opened PR 27 in the browser")

    async def test_t19_open_from_details(self):
        async with self.app():
            await self.type("view 25")  # #25 is merged, so it is not in the list
            await self.type("open")
            self.assertEqual(self.browser.opened, [url_of(25)])
            self.assertEqual(self.answer(), "Opened PR 25 in the browser")

    async def test_t20_not_a_number(self):
        async with self.app():
            for command in ("open abc", "open 0", "open 1 2", "open ²"):
                with self.subTest(command=command):
                    self.screen.answer("")
                    await self.type(command)
                    self.assertEqual(self.answer(), "Please enter a PR number")
                    self.assertEqual(self.browser.opened, [])

    async def test_t21_open_with_empty_list(self):
        async with self.app(open_prs=[]):
            await self.type("open")
            self.assertEqual(self.answer(), "Please enter a PR number")
            self.assertEqual(self.browser.opened, [])

    async def test_t22_pr_not_found(self):
        async with self.app():
            await self.type("open 999999")
            self.assertEqual(self.answer(), "PR 999999 not found")
            self.assertEqual(self.browser.opened, [])

    async def test_t23_offline(self):
        async with self.app():
            self.gh.error = OFFLINE
            await self.type("open 30")  # not in the list, so gh is asked for its URL
            self.assertEqual(self.answer(), "Cannot connect to GitHub")
            self.assertEqual(self.browser.opened, [])

    async def test_t24_browser_cannot_open(self):
        async with self.app():
            self.browser.returncode = 1
            await self.type("open 24")
            self.assertEqual(self.answer(), f"Cannot open the browser. Link: {url_of(24)}")

    async def test_t27_open_with_hash(self):
        async with self.app():
            await self.type("open #24")
            self.assertEqual(self.browser.opened, [url_of(24)])

    async def test_t28_open_after_going_back(self):
        async with self.app():
            await self.type("view 25")
            await self.pilot.press("escape")
            await self.settle()
            await self.type("open")
            self.assertEqual(self.browser.opened, [url_of(28)])  # the PR chosen in the list

    async def test_t29_browser_times_out(self):
        async with self.app():
            self.browser.timeout = True
            await self.type("open 24")
            self.assertEqual(self.answer(), f"Cannot open the browser. Link: {url_of(24)}")


if __name__ == "__main__":
    unittest.main()
