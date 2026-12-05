"""Runs the GitHub CLI (gh). Every call to GitHub goes through run_gh."""
import json
import subprocess

TIMEOUT_SECONDS = 30
OFFLINE_ERRORS = ("dial tcp", "error connecting", "no such host")


class GhError(Exception):
    """gh failed. The message can be shown to the user as it is."""


def run_gh(*args):
    """Run gh with the given arguments and return its JSON output."""
    try:
        result = subprocess.run(["gh", *args], capture_output=True, text=True,
                                timeout=TIMEOUT_SECONDS)
    except FileNotFoundError:
        raise GhError("The gh command is not installed") from None
    except subprocess.TimeoutExpired:
        raise GhError("Cannot connect to GitHub") from None
    if result.returncode != 0:
        raise GhError(user_message(result.stderr))
    return json.loads(result.stdout)


def user_message(stderr):
    """Turn what gh wrote when it failed into a message from the use cases."""
    if "not a git repository" in stderr:
        return "This folder is not a Git repository"
    if any(error in stderr for error in OFFLINE_ERRORS):
        return "Cannot connect to GitHub"
    lines = stderr.strip().splitlines()
    return lines[0] if lines else "gh failed"
