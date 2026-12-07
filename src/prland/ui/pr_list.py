"""The list of open PRs (UC1) and the command line under it."""
import asyncio
from typing import ClassVar

from textual.binding import BindingType
from textual.screen import Screen
from textual.widgets import DataTable, Header, Input, Static

from prland import browser, pull_requests
from prland.commands import USAGE, parse_command
from prland.gh import GhError


class PRListScreen(Screen):
    DEFAULT_CSS = "PRListScreen DataTable { height: 1fr; } PRListScreen #answer { padding: 0 1; }"
    BINDINGS: ClassVar[list[BindingType]] = [
        ("up", "move_cursor(-1)", "Choose the PR above"),
        ("down", "move_cursor(1)", "Choose the PR below"),
    ]

    def compose(self):
        yield Header()
        yield DataTable(cursor_type="row")
        yield Static(id="answer")
        yield Input(placeholder=f"Type a command: {', '.join(USAGE.values())}")

    async def on_mount(self):
        self.prs = {}
        table = self.query_one(DataTable)
        table.add_columns("#", "Title", "Checks")
        table.can_focus = False
        self.query_one(Input).focus()
        await self.show_list()

    def action_move_cursor(self, rows):
        table = self.query_one(DataTable)
        table.move_cursor(row=table.cursor_row + rows)

    async def on_input_submitted(self, event: Input.Submitted):
        """Run the typed command and show the answer."""
        event.input.value = ""
        if not event.value.strip():
            return
        try:
            command = parse_command(event.value)
        except ValueError as error:
            self.answer(str(error))
            return
        if command.name == "exit":
            self.app.exit()
        elif command.name == "list":
            await self.show_list()
        elif command.name == "open":
            await self.open_pr(command.number)

    def answer(self, text):
        self.query_one("#answer").update(text)

    async def show_list(self):
        """R1: get the open PRs and show them, or show why they cannot be shown."""
        table = self.query_one(DataTable)
        table.loading = True
        try:
            prs = await asyncio.to_thread(pull_requests.list_open)
            answer = "" if prs else await self.no_prs_message()
        except GhError as error:
            prs, answer = [], str(error)
        table.loading = False
        self.fill_table(prs)
        self.answer(answer)

    async def no_prs_message(self):
        repo = await asyncio.to_thread(pull_requests.repo_name)
        return f"No open pull requests in {repo}"

    def fill_table(self, prs):
        table = self.query_one(DataTable)
        table.clear()
        self.prs = {pr.number: pr for pr in prs}
        for pr in prs:
            table.add_row(f"#{pr.number}", pr.title, pr.checks, key=str(pr.number))
        table.display = bool(prs)

    def chosen_number(self):
        if not self.prs:
            return None
        table = self.query_one(DataTable)
        return int(table.coordinate_to_cell_key(table.cursor_coordinate).row_key.value)

    async def open_pr(self, number):
        """R3: open the typed PR, or the one chosen in the list."""
        number = number or self.chosen_number()
        if number is None:
            self.answer("Please enter a PR number")
            return
        try:
            url = await asyncio.to_thread(self.url_of, number)
        except GhError as error:
            self.answer(str(error))
            return
        self.answer(await asyncio.to_thread(browser.open_page, number, url))

    def url_of(self, number):
        pr = self.prs.get(number)
        return pr.url if pr else pull_requests.get_url(number)
