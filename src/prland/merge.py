"""Checks if a PR can be merged and merges it on GitHub (UC4 / R4)."""
from prland import history, pull_requests
from prland.gh import GhError, run_gh_text


def check_mergeable(pr):
    """Return an error message if the PR cannot be merged, or None if it can."""
    if pr.state == "MERGED":
        return f"PR {pr.number} is already merged"
    if pr.state != "OPEN":
        return f"PR {pr.number} is closed"
    if pr.is_draft:
        return f"Cannot merge PR {pr.number}: PR is a draft"
    status = pr.status
    if status == "fail":
        return f"Cannot merge PR {pr.number}: checks failed"
    if status == "pending":
        return f"Cannot merge PR {pr.number}: checks are still running"
    if status != "pass":
        return f"Cannot merge PR {pr.number}: no checks have passed"
    return None


def merge_pr(pr, repo=None, history_path=None):
    """R4: re-check the PR, merge it with --match-head-commit, and record the merge."""
    latest = pull_requests.get_pr(pr.number)
    if latest.head_oid != pr.head_oid:
        raise GhError(f"PR {pr.number} changed since it was checked. Run merge again")
    reason = check_mergeable(latest)
    if reason:
        raise GhError(reason)
    run_gh_text("pr", "merge", str(pr.number), "--merge", "--match-head-commit", pr.head_oid)
    if repo is None:
        try:
            repo = pull_requests.repo_name()
        except GhError:
            repo = ""
    try:
        history.record_action("merge", latest, repo, path=history_path)
    except OSError as error:
        return f"Merged PR {pr.number} (could not save history: {error.strerror})"
    return f"Merged PR {pr.number}"
