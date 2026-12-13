"""Checks and deletes the local branch and worktree of a merged PR (UC5 / R5)."""
import os
from dataclasses import dataclass, field
from pathlib import Path

from prland import history, pull_requests
from prland.gh import GhError
from prland.git import GitError, run_git


class NothingToCleanUp(GhError):
    """The PR has no local branch, so there is nothing to ask about."""


@dataclass(frozen=True)
class Cleanup:
    pr: pull_requests.PullRequest = field(compare=False)  # its checks may change, the branch may not
    branch: str
    tip: str                     # the last commit of the branch when it was checked
    folder: str | None = None    # the full path of the worktree, for git
    worktree: str | None = None  # the same folder from the repository, to show

    @property
    def targets(self):
        """What will be deleted, like: branch X and worktree ../wt-x."""
        if self.worktree:
            return f"branch {self.branch} and worktree {self.worktree}"
        return f"branch {self.branch}"


def plan_cleanup(number):
    """R5: find the branch and worktree of a merged PR and check that they can be deleted.

    Nothing is deleted here. Any reason not to delete raises GhError with the message.
    """
    pr = pull_requests.get_pr(number)
    if pr.state != "MERGED":
        raise GhError(f"PR {number} is not merged. Nothing deleted")
    branch = pr.head
    tip = branch_tip(branch)
    if not tip:
        raise NothingToCleanUp(f"Nothing to clean up for PR {number}")
    here = run_git("rev-parse", "--show-toplevel").strip()
    folder = worktree = None
    block = worktree_block(branch)
    if block:
        folder = block["worktree"]
        worktree = shown_path(folder, here)
        if block["main"] or same_folder(folder, here):
            raise GhError(f"Branch {branch} is checked out. Switch to another branch first. Nothing deleted")
        if "locked" in block:
            raise GhError(f"Worktree {worktree} is locked. Nothing deleted")
        if "prunable" in block:
            folder = worktree = None  # its folder is already gone; run_cleanup prunes what git still remembers
        elif run_git("-C", folder, "status", "--porcelain").strip():
            raise GhError(f"Worktree {worktree} has unsaved changes. Nothing deleted")
    if tip != pr.head_oid:
        raise GhError(f"Branch {branch} has commits that are not in PR {number}. Nothing deleted")
    return Cleanup(pr, branch, tip, folder, worktree)


def run_cleanup(plan, repo=None, history_path=None):
    """R5: check the PR again, delete its worktree and branch, and record it in history."""
    if plan_cleanup(plan.pr.number) != plan:
        raise GhError(f"PR {plan.pr.number} changed since it was checked. Run cleanup again. Nothing deleted")
    run_git("worktree", "prune")
    if plan.folder:
        run_git("worktree", "remove", plan.folder)
    try:
        run_git("branch", "-D", plan.branch)
    except GitError as error:
        if plan.folder:
            raise GhError(f"Deleted worktree {plan.worktree}, but not branch {plan.branch}: {error}") from None
        raise
    return f"Deleted {plan.targets}" + history.save_action("cleanup", plan.pr, repo, path=history_path)


def branch_tip(branch):
    """Return the last commit of a local branch, or an empty string if there is no such branch."""
    ref = f"refs/heads/{branch}"
    for line in run_git("for-each-ref", "--format=%(refname) %(objectname)", ref).splitlines():
        name, _, commit = line.rpartition(" ")
        if name == ref:
            return commit
    return ""


def worktree_block(branch):
    """Return what git says about the worktree that has the branch checked out, or None.

    The keys are git's own words, such as worktree, locked and prunable, plus main.
    """
    blocks = run_git("worktree", "list", "--porcelain", "-z").split("\0\0")
    for index, block in enumerate(blocks):
        fields = dict(field.partition(" ")[::2] for field in block.strip("\0").split("\0") if field)
        if fields.get("branch") == f"refs/heads/{branch}":
            return fields | {"main": index == 0}
    return None


def shown_path(folder, here):
    """The folder as the user sees it: from the repository, with / on every OS, like ../wt-x."""
    try:
        return Path(os.path.relpath(os.path.realpath(folder), os.path.realpath(here))).as_posix()
    except ValueError:  # on Windows, a folder on another drive has no relative path
        return Path(folder).as_posix()


def same_folder(first, second):
    """Return True if both paths point to the same folder."""
    return os.path.realpath(first) == os.path.realpath(second)
