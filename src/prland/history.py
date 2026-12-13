"""Saves merge and clean-up actions to ~/.prland/history.json and reads them back."""
import json
from datetime import datetime, timezone
from pathlib import Path

from prland import pull_requests
from prland.gh import GhError

HISTORY_PATH = Path.home() / ".prland" / "history.json"
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
ACTION_NAMES = {"merge": "Merged", "cleanup": "Cleaned up"}


class HistoryError(OSError):
    """The history file is damaged. The message can be shown to the user as it is."""

    def __init__(self):
        super().__init__(None, "Cannot read the history file")

    def __str__(self):
        return self.strerror


def record_action(action, pr, repo, path=None):
    """Append a merge or clean-up action to the history JSON file."""
    target = Path(path) if path is not None else HISTORY_PATH
    entries = load_actions(target)
    entries.append({
        "action": action,
        "repo": repo,
        "pr_number": pr.number,
        "title": pr.title,
        "branch": pr.head,
        "timestamp": datetime.now(timezone.utc).strftime(TIME_FORMAT),
    })
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def save_action(action, pr, repo=None, path=None):
    """Record an action and return what to add to its message, which is empty unless it failed."""
    if repo is None:
        try:
            repo = pull_requests.repo_name()
        except GhError:
            repo = ""
    try:
        record_action(action, pr, repo, path=path)
    except OSError as error:
        return f" (could not save history: {error.strerror})"
    return ""


def read_actions(repo, path=None):
    """R6: return the actions of one repository as rows to show, the newest first."""
    target = Path(path) if path is not None else HISTORY_PATH
    entries = [entry for entry in load_actions(target) if entry["repo"] == repo]
    entries.sort(key=lambda entry: entry["timestamp"], reverse=True)
    return [
        (local_time(entry["timestamp"]), ACTION_NAMES[entry["action"]],
         f"#{entry['pr_number']}", entry["title"])
        for entry in entries
    ]


def load_actions(target):
    """Return every saved action, or an empty list if nothing is saved yet."""
    if not target.exists():
        return []
    try:
        entries = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise HistoryError() from None
    if not isinstance(entries, list) or not all(map(is_valid, entries)):
        raise HistoryError()
    return entries


def is_valid(entry):
    """Check that a saved entry has every field in the right form."""
    if not isinstance(entry, dict) or entry.get("action") not in ACTION_NAMES:
        return False
    if not all(isinstance(entry.get(key), str) for key in ("repo", "title", "branch", "timestamp")):
        return False
    try:
        datetime.strptime(entry["timestamp"], TIME_FORMAT)
    except ValueError:
        return False
    return isinstance(entry.get("pr_number"), int)


def local_time(timestamp):
    """Turn a saved UTC timestamp into local time"""
    saved = datetime.strptime(timestamp, TIME_FORMAT).replace(tzinfo=timezone.utc)
    return saved.astimezone().strftime("%Y-%m-%d %H:%M")
