"""Headless UI and git integration tests for cleaning up after a merged PR (UC5 / R5)."""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from textual.widgets import Input, Static

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prland.checks import Check
from prland.gh import GhError
from prland.pull_requests import PullRequest
from prland.ui.app import PRLandApp

REPO = "2627-Gasal-KPPL/kpplb_group25_prLand"


def run_git(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


def make_repo(base):
    """Create a temporary git repo with an initial commit on main."""
    repo = Path(base) / "repo"
    repo.mkdir()
    run_git(repo, "init", "-b", "main")
    run_git(repo, "config", "user.name", "Tester")
    run_git(repo, "config", "user.email", "tester@example.com")
    run_git(repo, "config", "commit.gpgsign", "false")  # a signing setup on the machine must not break the test
    (repo / "README.md").write_text("hello\n", encoding="utf-8")
    run_git(repo, "add", "README.md")
    run_git(repo, "commit", "-m", "initial")
    return repo


def add_branch_commit(repo, branch, filename="feature.txt", content="work\n"):
    """Create a branch with one commit and return its SHA, then return to main."""
    run_git(repo, "checkout", "-b", branch)
    (repo / filename).write_text(content, encoding="utf-8")
    run_git(repo, "add", filename)
    run_git(repo, "commit", "-m", f"commit on {branch}")
    sha = run_git(repo, "rev-parse", "HEAD")
    run_git(repo, "checkout", "main")
    return sha


def make_pr(number=25, title="Sprint1 view pr details", head="feat", state="MERGED", head_oid="abc"):
    return PullRequest(
        number=number,
        title=title,
        url=f"https://github.com/{REPO}/pull/{number}",
        author="musyaree",
        head=head,
        base="main",
        review="Approved",
        checks=[Check("CI", "pass")],
        head_oid=head_oid,
        state=state,
        is_draft=False,
    )


async def wait_workers(screen):
    for _ in range(100):
        if not any(worker.is_running for worker in screen.workers):
            return
        await asyncio.sleep(0.02)


async def submit(pilot, screen, text):
    command_input = screen.query_one(Input)
    command_input.value = text
    await pilot.press("enter")
    await pilot.pause(0.05)
    await wait_workers(screen)


class TestCleanupPR(unittest.IsolatedAsyncioTestCase):
    @contextmanager
    def temp_env(self):
        old_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp)
            hist_file = Path(tmp) / "history.json"
            os.chdir(repo)
            try:
                yield Path(tmp), repo, hist_file
            finally:
                os.chdir(old_cwd)

    @contextmanager
    def app_patches(self, hist_file, get_pr=None, open_prs=(), repo_name=REPO):
        with (
            patch("prland.history.HISTORY_PATH", hist_file),
            patch("prland.pull_requests.list_open", return_value=list(open_prs)),
            patch("prland.pull_requests.repo_name", return_value=repo_name),
            patch("prland.pull_requests.get_pr", side_effect=get_pr) if callable(get_pr)
            else patch("prland.pull_requests.get_pr", return_value=get_pr),
        ):
            yield

    async def test_cleanup_branch_and_worktree_happy_and_cancel(self):
        with self.temp_env() as (tmp, repo, hist_file):
            sha = add_branch_commit(repo, "feat")
            wt = tmp / "wt-feat"
            run_git(repo, "worktree", "add", str(wt), "feat")
            pr = make_pr(25, head="feat", state="MERGED", head_oid=sha)

            with self.app_patches(hist_file, get_pr=pr):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    # Cancel with "no" -> nothing deleted
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Delete branch feat and worktree ../wt-feat? (yes/no)",
                    )
                    await submit(pilot, screen, "no")
                    self.assertEqual(str(answer.content), "Clean up cancelled")
                    self.assertTrue(wt.exists())

                    # Cancel with Esc -> nothing deleted
                    await submit(pilot, screen, "cleanup 25")
                    await pilot.press("escape")
                    await pilot.pause(0.05)
                    self.assertEqual(str(answer.content), "Clean up cancelled")
                    self.assertTrue(wt.exists())

                    # Confirm with "yes" -> deletes worktree + branch, records history
                    await submit(pilot, screen, "cleanup 25")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(
                        str(answer.content),
                        "Deleted branch feat and worktree ../wt-feat",
                    )
                    self.assertFalse(wt.exists())
                    self.assertEqual(run_git(repo, "branch", "--list", "feat"), "")
                    entries = json.loads(hist_file.read_text(encoding="utf-8"))
                    self.assertEqual(len(entries), 1)
                    self.assertEqual(entries[0]["action"], "cleanup")
                    self.assertEqual(entries[0]["pr_number"], 25)
                    self.assertEqual(entries[0]["branch"], "feat")

    async def test_cleanup_branch_only_and_from_subfolder(self):
        with self.temp_env() as (tmp, repo, hist_file):
            sha = add_branch_commit(repo, "feat")
            wt = tmp / "wt-feat"
            run_git(repo, "worktree", "add", str(wt), "feat")
            sub = repo / "sub"
            sub.mkdir()
            os.chdir(sub)
            pr = make_pr(25, head="feat", state="MERGED", head_oid=sha)

            # Subfolder still shows ../wt-feat
            with self.app_patches(hist_file, get_pr=pr):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Delete branch feat and worktree ../wt-feat? (yes/no)",
                    )
                    await submit(pilot, screen, "no")

            # Remove worktree, then cleanup deletes branch only
            run_git(repo, "worktree", "remove", str(wt))
            with self.app_patches(hist_file, get_pr=pr):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(str(answer.content), "Delete branch feat? (yes/no)")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "Deleted branch feat")
                    self.assertEqual(run_git(repo, "branch", "--list", "feat"), "")

    async def test_post_merge_cleanup_flows(self):
        with self.temp_env() as (_tmp, repo, hist_file):
            sha = add_branch_commit(repo, "feat")
            pr_open = make_pr(25, head="feat", state="OPEN", head_oid=sha)
            pr_merged = make_pr(25, head="feat", state="MERGED", head_oid=sha)

            with (
                patch("prland.history.HISTORY_PATH", hist_file),
                patch("prland.pull_requests.list_open", side_effect=[[pr_open], []]),
                patch("prland.pull_requests.repo_name", return_value=REPO),
                patch("prland.pull_requests.get_pr", side_effect=[pr_open, pr_open, pr_merged, pr_merged]),
                patch("prland.merge.run_gh_text", return_value=""),
            ):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    await submit(pilot, screen, "merge 25")
                    self.assertEqual(
                        str(answer.content),
                        "Merge PR #25 (Sprint1 view pr details)? (yes/no)",
                    )
                    await submit(pilot, screen, "yes")
                    self.assertEqual(
                        str(answer.content),
                        f"Merged PR 25\nNo open pull requests in {REPO}\nDelete branch feat? (yes/no)",
                    )
                    await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "Deleted branch feat")
                    self.assertEqual(run_git(repo, "branch", "--list", "feat"), "")
                    entries = json.loads(hist_file.read_text(encoding="utf-8"))
                    self.assertEqual([e["action"] for e in entries], ["merge", "cleanup"])

    async def test_post_merge_no_local_branch_and_offline_after_merge(self):
        with self.temp_env() as (_tmp, _repo, hist_file):
            pr_open = make_pr(25, head="no-local-branch", state="OPEN", head_oid="abc")
            pr_merged = make_pr(25, head="no-local-branch", state="MERGED", head_oid="abc")

            # No local branch -> shows only Merged PR 25
            with (
                patch("prland.history.HISTORY_PATH", hist_file),
                patch("prland.pull_requests.list_open", side_effect=[[pr_open], [pr_open]]),
                patch("prland.pull_requests.repo_name", return_value=REPO),
                patch("prland.pull_requests.get_pr", side_effect=[pr_open, pr_open, pr_merged]),
                patch("prland.merge.run_gh_text", return_value=""),
            ):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    await submit(pilot, screen, "merge 25")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "Merged PR 25")

                    # Typing yes again does not trigger anything
                    await submit(pilot, screen, "yes")
                    self.assertIn("Unknown command", str(answer.content))

            # Offline right after merge -> shows Merged PR 25 + Cannot connect to GitHub once
            with (
                patch("prland.history.HISTORY_PATH", hist_file),
                patch("prland.pull_requests.list_open", side_effect=[[pr_open], GhError("Cannot connect to GitHub")]),
                patch("prland.pull_requests.repo_name", return_value=REPO),
                patch("prland.pull_requests.get_pr", side_effect=[pr_open, pr_open, GhError("Cannot connect to GitHub")]),
                patch("prland.merge.run_gh_text", return_value=""),
            ):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    await submit(pilot, screen, "merge 25")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(str(answer.content), "Merged PR 25\nCannot connect to GitHub")

    async def test_cleanup_refusal_cases(self):
        with self.temp_env() as (tmp, repo, hist_file):
            sha = add_branch_commit(repo, "feat")
            add_branch_commit(repo, "other/x", filename="sub.txt")

            with self.app_patches(hist_file, get_pr=make_pr(25, head="feat", state="MERGED", head_oid=sha)):
                app = PRLandApp()
                async with app.run_test() as pilot:
                    await pilot.pause(0.1)
                    screen = app.screen
                    await wait_workers(screen)
                    answer = screen.query_one("#answer", Static)

                    # Invalid or missing PR number
                    for bad in ("cleanup", "cleanup abc", "cleanup 0"):
                        await submit(pilot, screen, bad)
                        self.assertEqual(str(answer.content), "Please enter a PR number")

                    # PR not found
                    with patch("prland.pull_requests.get_pr", side_effect=GhError("PR 999999 not found")):
                        await submit(pilot, screen, "cleanup 999999")
                    self.assertEqual(str(answer.content), "PR 999999 not found")

                    # Offline
                    with patch("prland.pull_requests.get_pr", side_effect=GhError("Cannot connect to GitHub")):
                        await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(str(answer.content), "Cannot connect to GitHub")

                    # PR not merged
                    with patch("prland.pull_requests.get_pr", return_value=make_pr(25, head="feat", state="OPEN", head_oid=sha)):
                        await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(str(answer.content), "PR 25 is not merged. Nothing deleted")

                    # Prefix collision: other/x exists, but PR branch "other" does not
                    with patch("prland.pull_requests.get_pr", return_value=make_pr(25, head="other", state="MERGED", head_oid=sha)):
                        await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(str(answer.content), "Nothing to clean up for PR 25")

                    # Branch has commits not in PR
                    with patch("prland.pull_requests.get_pr", return_value=make_pr(25, head="feat", state="MERGED", head_oid="other_sha")):
                        await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Branch feat has commits that are not in PR 25. Nothing deleted",
                    )

                    # Checked-out branch in main folder
                    run_git(repo, "checkout", "feat")
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Branch feat is checked out. Switch to another branch first. Nothing deleted",
                    )
                    run_git(repo, "checkout", "main")

                    # Worktree with unsaved changes
                    wt = tmp / "wt-feat"
                    run_git(repo, "worktree", "add", str(wt), "feat")
                    (wt / "dirty.txt").write_text("unsaved", encoding="utf-8")
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Worktree ../wt-feat has unsaved changes. Nothing deleted",
                    )
                    (wt / "dirty.txt").unlink()

                    # Locked worktree
                    run_git(repo, "worktree", "lock", str(wt))
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(
                        str(answer.content),
                        "Worktree ../wt-feat is locked. Nothing deleted",
                    )
                    run_git(repo, "worktree", "unlock", str(wt))

                    # Changed after question asked (dirty file added before yes)
                    await submit(pilot, screen, "cleanup 25")
                    (wt / "late.txt").write_text("late", encoding="utf-8")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(
                        str(answer.content),
                        "Worktree ../wt-feat has unsaved changes. Nothing deleted",
                    )
                    self.assertTrue(wt.exists())
                    (wt / "late.txt").unlink()

                    # Prunable worktree (folder deleted by hand) -> branch still deleted
                    shutil.rmtree(wt)
                    hist_file.write_text("{broken", encoding="utf-8")
                    await submit(pilot, screen, "cleanup 25")
                    self.assertEqual(str(answer.content), "Delete branch feat? (yes/no)")
                    await submit(pilot, screen, "yes")
                    self.assertEqual(
                        str(answer.content),
                        "Deleted branch feat (could not save history: Cannot read the history file)",
                    )
                    self.assertEqual(run_git(repo, "branch", "--list", "feat"), "")


if __name__ == "__main__":
    unittest.main()
