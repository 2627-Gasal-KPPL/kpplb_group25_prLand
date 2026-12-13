"""Runs git on this computer. Every call to git goes through run_git."""
import subprocess

from prland.gh import GhError

TIMEOUT_SECONDS = 30


class GitError(GhError):
    """git failed. It is a GhError, so the screen shows it the same way."""


def run_git(*args):
    """Run git with the given arguments and return its plain text output."""
    try:
        result = subprocess.run(["git", *args], capture_output=True, text=True, check=False,
                                # gh and git print UTF-8, but Windows would read it as its own code page
                                encoding="utf-8", errors="replace",
                                timeout=TIMEOUT_SECONDS)
    except FileNotFoundError:
        raise GitError("The git command is not installed") from None
    except subprocess.TimeoutExpired:
        raise GitError("git did not answer") from None
    except OSError as error:
        raise GitError(f"Cannot run git: {error.strerror}") from None
    if result.returncode != 0:
        raise GitError(git_message(result.stderr))
    return result.stdout


def git_message(stderr):
    """Turn what git wrote when it failed into a short message."""
    if "not a git repository" in stderr:
        return "This folder is not a Git repository"
    lines = stderr.strip().splitlines()
    return lines[0].removeprefix("fatal: ").removeprefix("error: ") if lines else "git failed"
