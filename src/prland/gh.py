"""Runs the GitHub CLI (gh). Every call to GitHub goes through run_gh."""
import json
import re
import subprocess

TIMEOUT_SECONDS = 30
OFFLINE_ERRORS = ("dial tcp", "error connecting", "no such host")
PR_NOT_FOUND = re.compile(r"Could not resolve to a PullRequest with the number of (\d+)")
PR_CHANGED = "PR changed since it was checked. Run merge again"


class GhError(Exception):
    """gh failed. The message can be shown to the user as it is."""


class PRChanged(GhError):
    """GitHub refused a merge because the PR got new commits. gh does not say which PR."""


def run_gh_text(*args):
    """Run gh with the given arguments and return its plain text output."""
    try:
        result = subprocess.run(["gh", *args], capture_output=True, text=True, check=False,
                                # gh and git print UTF-8, but Windows would read it as its own code page
                                encoding="utf-8", errors="replace",
                                timeout=TIMEOUT_SECONDS)
    except FileNotFoundError:
        raise GhError("The gh command is not installed") from None
    except subprocess.TimeoutExpired:
        raise GhError("Cannot connect to GitHub") from None
    except OSError as error:
        raise GhError(f"Cannot run gh: {error.strerror}") from None
    if result.returncode != 0:
        message = user_message(result.stderr)
        raise (PRChanged if message == PR_CHANGED else GhError)(message)
    return result.stdout


def run_gh(*args):
    """Run gh with the given arguments and return its JSON output."""
    try:
        return json.loads(run_gh_text(*args))
    except json.JSONDecodeError:
        raise GhError("gh gave an answer PRLand cannot read") from None


def user_message(stderr):
    """Turn what gh wrote when it failed into a message from the use cases."""
    if "not a git repository" in stderr:
        return "This folder is not a Git repository"
    not_found = PR_NOT_FOUND.search(stderr)
    if not_found:
        return f"PR {not_found.group(1)} not found"
    if any(error in stderr for error in OFFLINE_ERRORS):
        return "Cannot connect to GitHub"
    lowered = stderr.lower()
    if "head branch was modified" in lowered or "match-head-commit" in lowered or "does not match" in lowered:
        return PR_CHANGED
    lines = stderr.strip().splitlines()
    return lines[0] if lines else "gh failed"
