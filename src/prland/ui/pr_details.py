"""The details of one PR (UC2). They take the place of the list."""
from rich.console import Group
from rich.table import Table
from rich.text import Text
from textual.containers import VerticalScroll
from textual.widgets import Static

COLORS = {
    "pass": "green",
    "fail": "red",
    "pending": "yellow",
}


class PRDetails(VerticalScroll):
    """Shows one PullRequest. It cannot take the focus, so the command line keeps it."""
    DEFAULT_CSS = "PRDetails { height: 1fr; padding: 0 1; }"
    can_focus = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pr = None  # the PR shown now, used by commands typed without a number

    def compose(self):
        yield Static()

    def show_pr(self, pr):
        """R2: show the title, author, branch, review status, and each check."""
        self.pr = pr
        self.query_one(Static).update(Group(
            Text(f"PR #{pr.number}: {pr.title}", style="bold"),
            f"Author: {pr.author}",
            f"Branch: {pr.head} → {pr.base}",
            f"Review: {pr.review}",
            "",
            checks_table(pr.checks) if pr.checks else "No checks",
        ))
        self.scroll_home(animate=False)


def checks_table(checks):
    """A table of the checks, with a color for each result."""
    table = Table("Name", "Result", box=None, padding=(0, 3, 0, 0))
    for check in checks:
        table.add_row(check.name, Text(check.result, style=COLORS[check.result]))
    return table