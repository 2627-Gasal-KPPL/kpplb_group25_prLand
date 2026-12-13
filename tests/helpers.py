"""Fake gh, git and browser, and a base class for the headless tests."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from textual.widgets import DataTable, Input, Static

# So prland can be imported without installing it.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prland.ui.app import PRLandApp

REPO = "2627-Gasal-KPPL/kpplb_group25_prLand"
NOT_FOUND = "GraphQL: Could not resolve to a PullRequest with the number of {}. (repository.pullRequest)"
OFFLINE = "error connecting to api.github.com"
NOT_A_REPO = "failed to run git: fatal: not a git repository (or any of the parent directories): .git"
HEAD_MODIFIED = "GraphQL: Head branch was modified. Review and try the merge again. (mergePullRequest)"
NOT_MERGEABLE = "GraphQL: Pull Request is not mergeable (mergePullRequest)"


def url_of(number):
    return f"https://github.com/{REPO}/pull/{number}"


def check_run(conclusion, status="COMPLETED"):
    return {"__typename": "CheckRun", "name": "build", "status": status, "conclusion": conclusion}


def pr_row(number, title, checks=(), state="OPEN", draft=False):
    return {
        "number": number,
        "title": title,
        "url": url_of(number),
        "author": {"login": "musyaree"},
        "headRefName": f"branch-{number}",
        "baseRefName": "main",
        "headRefOid": f"sha{number}",
        "state": state,
        "isDraft": draft,
        "reviewDecision": "",
        "statusCheckRollup": list(checks),
    }


OPEN_PRS = [
    pr_row(28, "Stale check", [check_run("STALE")]),
    pr_row(27, "No checks"),
    pr_row(26, "Check still running", [check_run("", status="IN_PROGRESS")]),
    pr_row(24, "Passing checks", [
        check_run("SUCCESS"),
        {"__typename": "StatusContext", "context": "ci", "state": "SUCCESS"},
    ]),
    pr_row(23, "One failing check", [
        check_run("SUCCESS"),
        check_run("", status="IN_PROGRESS"),
        check_run("FAILURE"),
    ]),
]
MERGED_PRS = [pr_row(25, "A merged PR", state="MERGED")]
CLOSED_PRS = [pr_row(22, "A closed PR", state="CLOSED")]


class FakeGh:
    """Stands in for the gh process that run_gh() starts, and answers like gh would."""

    def __init__(self, open_prs=OPEN_PRS, error=None, errors=None, timeout=False):
        self.open_prs = copy.deepcopy(list(open_prs))  # copies, so a test cannot change OPEN_PRS
        self.other_prs = copy.deepcopy(MERGED_PRS + CLOSED_PRS)
        self.error = error  # stderr for every call
        self.errors = errors or {}  # stderr for one command, e.g. {("repo", "view"): OFFLINE}
        self.timeout = timeout
        self.calls = []

    def __call__(self, cmd, **_):
        args = tuple(cmd[1:])
        self.calls.append(args)
        if self.timeout:
            raise subprocess.TimeoutExpired(cmd, 30)
        error = self.error or self.errors.get(args[:2]) or self.not_found(args) or self.refused(args)
        if error:
            return subprocess.CompletedProcess(cmd, 1, "", error)
        answer = self.answer(args)
        return subprocess.CompletedProcess(cmd, 0, "" if answer is None else json.dumps(answer), "")

    def find(self, number):
        return next((row for row in self.open_prs + self.other_prs if row["number"] == number), None)

    def not_found(self, args):
        if args[:2] == ("pr", "view") and self.find(int(args[2])) is None:
            return NOT_FOUND.format(args[2])
        return None

    def refused(self, args):
        """Refuse a merge like GitHub: the PR must be open and still have the commit that was sent."""
        if args[:2] != ("pr", "merge"):
            return None
        row = self.find(int(args[2]))
        if row is None:
            return NOT_FOUND.format(args[2])
        if row["state"] != "OPEN":
            return NOT_MERGEABLE
        if args[args.index("--match-head-commit") + 1] != row["headRefOid"]:
            return HEAD_MODIFIED
        return None

    def answer(self, args):
        if args[:2] == ("pr", "list"):
            return self.open_prs
        if args[:2] == ("repo", "view"):
            return {"nameWithOwner": REPO}
        if args[:2] == ("pr", "view"):
            row = self.find(int(args[2]))
            return {"url": row["url"]} if args[-1] == "url" else row
        if args[:2] == ("pr", "merge"):
            self.merge(int(args[2]))
            return None  # gh pr merge prints nothing when it is not run in a terminal
        raise AssertionError(f"Unexpected gh call: {args}")

    def merge(self, number):
        """Merge an open PR: it leaves the list and is MERGED from now on."""
        row = self.find(number)
        self.open_prs.remove(row)
        self.other_prs.append(row | {"state": "MERGED"})


class FakeGit:
    """Stands in for git, for a repository with no local branch of any PR unless one is added."""

    def __init__(self):
        self.branches = {}  # name -> last commit
        self.calls = []

    def __call__(self, cmd, **_):
        args = tuple(cmd[1:])
        self.calls.append(args)
        return subprocess.CompletedProcess(cmd, 0, self.answer(args), "")

    def answer(self, args):
        if args[0] == "for-each-ref":
            name = args[-1].removeprefix("refs/heads/")
            return f"refs/heads/{name} {self.branches[name]}\n" if name in self.branches else ""
        if args[:2] == ("rev-parse", "--show-toplevel"):
            return "/repo\n"
        if args[:2] == ("worktree", "list"):
            return "worktree /repo\0HEAD sha0\0branch refs/heads/main\0\0"
        raise AssertionError(f"Unexpected git call: {args}")


class FakeBrowser:
    """Stands in for the browser that open_page() opens."""

    def __init__(self):
        self.opened = []
        self.returncode = 0
        self.timeout = False

    def __call__(self, cmd, **_):
        if self.timeout:
            raise subprocess.TimeoutExpired(cmd, 10)
        self.opened.append(cmd[-1])
        return subprocess.CompletedProcess(cmd, self.returncode)


def fake_subprocess(run):
    return SimpleNamespace(run=run, DEVNULL=subprocess.DEVNULL, TimeoutExpired=subprocess.TimeoutExpired)


class AppTest(unittest.IsolatedAsyncioTestCase):
    @asynccontextmanager
    async def app(self, **gh_options):
        self.gh = FakeGh(**gh_options)
        self.git = FakeGit()
        self.browser = FakeBrowser()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history_file = Path(folder.name) / "history.json"  # never the real ~/.prland
        with (
            patch("prland.gh.subprocess", fake_subprocess(self.gh)),
            patch("prland.git.subprocess", fake_subprocess(self.git)),
            patch("prland.browser.subprocess", fake_subprocess(self.browser)),
            patch("prland.history.HISTORY_PATH", self.history_file),
        ):
            app = PRLandApp()
            async with app.run_test() as pilot:
                self.pilot = pilot
                await self.settle()
                self.screen = app.screen
                self.table = self.screen.query_one(DataTable)
                yield

    async def settle(self):
        await self.pilot.app.workers.wait_for_complete()
        await self.pilot.pause()

    async def type(self, text):
        await self.pilot.press(*text, "enter")
        await self.settle()

    def answer(self):
        return str(self.screen.query_one("#answer", Static).content)

    def assert_command_line_at_bottom(self):
        """The command line stays at the bottom of the screen, also when the list is hidden."""
        self.assertEqual(self.screen.query_one(Input).region.bottom, self.screen.size.height)

    def rows(self):
        return [[str(cell) for cell in self.table.get_row_at(i)] for i in range(self.table.row_count)]

    def gh_calls(self, *command):
        return [args for args in self.gh.calls if args[:len(command)] == command]
