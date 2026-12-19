"""Turns the checks of a PR into Check objects and into one word for all of them."""
from dataclasses import dataclass

# STALE: GitHub stopped waiting for the check, so it will never finish.
FAILED = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE"}
PASSED = {"SUCCESS", "NEUTRAL", "SKIPPED"}


@dataclass(frozen=True)
class Check:
    name: str
    result: str  # pass, fail, or pending


def check_result(check):
    """The result of one check: pass, fail or pending."""
    # A CheckRun (GitHub Actions) has a conclusion once it ends; a StatusContext has a state.
    result = check.get("state") or check.get("conclusion") or "PENDING"
    if result in FAILED:
        return "fail"
    return "pass" if result in PASSED else "pending"


def to_check(check):
    """One check from gh as a Check."""
    # A CheckRun has a name; a StatusContext has a context instead.
    name = check.get("name") or check.get("context")
    return Check(name, check_result(check))


def overall_status(checks):
    """One word for a list of Checks: the worst result, or none without checks."""
    if not checks:
        return "none"
    results = {check.result for check in checks}
    # fail is worse than pending, and pending is worse than pass
    for word in ("fail", "pending"):
        if word in results:
            return word
    return "pass"
