"""Gets the pull requests of the current repository from GitHub."""
from dataclasses import dataclass

from prland.checks import overall_status
from prland.gh import run_gh

LIST_LIMIT = 100


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    url: str
    checks: str


def list_open():
    """R1: the open PRs, newest first."""
    rows = run_gh("pr", "list", "--state", "open", "--limit", str(LIST_LIMIT),
                  "--json", "number,title,url,statusCheckRollup")
    return [PullRequest(row["number"], row["title"], row["url"],
                        overall_status(row["statusCheckRollup"])) for row in rows]


def repo_name():
    """The owner/name of the current repository."""
    return run_gh("repo", "view", "--json", "nameWithOwner")["nameWithOwner"]


def get_url(number):
    """R3: the page URL of a PR."""
    return run_gh("pr", "view", str(number), "--json", "url")["url"]
