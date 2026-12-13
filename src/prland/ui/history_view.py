"""The history of merges and clean-ups (UC6). It takes the place of the list."""
from rich.table import Table
from rich.text import Text
from textual.containers import VerticalScroll
from textual.widgets import Static


class HistoryView(VerticalScroll):
    """Shows saved actions. It cannot take the focus, so the command line keeps it."""
    DEFAULT_CSS = "HistoryView { height: 1fr; padding: 0 1; }"
    can_focus = False

    def compose(self):
        yield Static()

    def show_rows(self, rows):
        """R6: show each action with its time, type, PR number, and title."""
        table = Table("Time", "Action", "PR", "Title", box=None, padding=(0, 3, 0, 0))
        for row in rows:
            table.add_row(*map(Text, row))
        self.query_one(Static).update(table)
        self.scroll_home(animate=False)
