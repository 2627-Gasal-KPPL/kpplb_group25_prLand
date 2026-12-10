"""Saves merge and clean-up actions to ~/.prland/history.json."""
import json
from datetime import UTC, datetime
from pathlib import Path

HISTORY_PATH = Path.home() / ".prland" / "history.json"


def record_action(action, pr, repo, path=None):
    """Append a merge or clean-up action to the history JSON file."""
    target = Path(path) if path is not None else HISTORY_PATH
    entries = []
    if target.exists():
        entries = json.loads(target.read_text(encoding="utf-8"))
    entries.append({
        "action": action,
        "repo": repo,
        "pr_number": pr.number,
        "title": pr.title,
        "branch": pr.head,
        "timestamp": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
