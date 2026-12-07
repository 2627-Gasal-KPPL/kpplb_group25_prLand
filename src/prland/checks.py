"""Turns the checks of a PR into the words pass, fail, pending and none."""
# STALE: GitHub stopped waiting for the check, so it will never finish.
FAILED = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE"}
PASSED = {"SUCCESS", "NEUTRAL", "SKIPPED"}


def check_result(check):
    """The result of one check: pass, fail or pending."""
    # A CheckRun (GitHub Actions) has a conclusion once it ends; a StatusContext has a state.
    result = check.get("state") or check.get("conclusion") or "PENDING"
    if result in FAILED:
        return "fail"
    return "pass" if result in PASSED else "pending"


def overall_status(checks):
    """One word for all checks of a PR: the worst result, or none without checks."""
    if not checks:
        return "none"
    results = {check_result(check) for check in checks}
    for word in ("fail", "pending"):
        if word in results:
            return word
    return "pass"
