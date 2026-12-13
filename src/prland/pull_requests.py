"""Gets the pull requests of the current repository from GitHub."""
from dataclasses import dataclass

from prland.checks import Check, overall_status, to_check
from prland.gh import run_gh

LIST_LIMIT = 100
# The list and the details ask gh for the same fields, so both get the same PullRequest.
FIELDS = "number,title,url,author,headRefName,baseRefName,headRefOid,state,isDraft,reviewDecision,statusCheckRollup"
REVIEW_WORDS = {
    "APPROVED": "Approved",
    "CHANGES_REQUESTED": "Changes requested",
    "REVIEW_REQUIRED": "Review required",
    "": "No review needed",
}


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    url: str
    author: str             # GitHub username
    head: str               # the branch with the changes
    base: str               # the branch to merge into
    review: str             # a word from review_label()
    checks: list[Check]
    head_oid: str = ""      # head commit SHA, used to detect changes before merge
    state: str = "OPEN"     # OPEN, MERGED, or CLOSED
    is_draft: bool = False

    @property
    def status(self):
        """One word for all checks, for the Checks column of the list."""
        return overall_status(self.checks)


def review_label(value):
    """R2: the word for a reviewDecision from gh, or the value itself if it is new."""
    return REVIEW_WORDS.get(value, value)


def to_pull_request(row):
    """Turn the JSON of one PR from gh into a PullRequest."""
    return PullRequest(
        number=row["number"],
        title=row["title"],
        url=row["url"],
        author=row["author"]["login"],
        head=row["headRefName"],
        base=row["baseRefName"],
        review=review_label(row["reviewDecision"]),
        checks=[to_check(check) for check in row["statusCheckRollup"]],
        head_oid=row.get("headRefOid", ""),
        state=row.get("state", "OPEN"),
        is_draft=bool(row.get("isDraft", False)),
    )


def list_open():
    """R1: the open PRs, newest first."""
    rows = run_gh("pr", "list", "--state", "open", "--limit", str(LIST_LIMIT),
                  "--json", FIELDS)
    return [to_pull_request(row) for row in rows]


def get_pr(number):
    """R2: one PR by its number, also when it is merged or closed."""
    row = run_gh("pr", "view", str(number), "--json", FIELDS)
    return to_pull_request(row)


def repo_name():
    """The owner/name of the current repository."""
    return run_gh("repo", "view", "--json", "nameWithOwner")["nameWithOwner"]


def get_url(number):
    """R3: the page URL of a PR."""
    return run_gh("pr", "view", str(number), "--json", "url")["url"]
