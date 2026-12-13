"""The list of open PRs (UC1), the PR details (UC2), merge (UC4), clean up (UC5), the history (UC6), and the command line."""
import asyncio
from typing import ClassVar

from textual import work
from textual.binding import BindingType
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Header, Input, Static

from prland import browser, cleanup, history, merge, pull_requests
from prland.commands import USAGE, parse_command
from prland.gh import GhError
from prland.ui.history_view import HistoryView
from prland.ui.pr_details import PRDetails


class PRListScreen(Screen):
    # #views fills the middle even when the list is hidden, so the command line stays at the bottom.
    DEFAULT_CSS = (
        "PRListScreen #views { height: 1fr; } PRListScreen DataTable { height: 1fr; } "
        "PRListScreen #answer { padding: 0 1; }"
    )
    BINDINGS: ClassVar[list[BindingType]] = [
        ("up", "move_cursor(-1)", "Choose the PR above"),
        ("down", "move_cursor(1)", "Choose the PR below"),
        ("escape", "go_back", "Back to the list"),
    ]

    def compose(self):
        yield Header()
        with Vertical(id="views"):
            yield DataTable(cursor_type="row")
            yield PRDetails(id="details")
            yield HistoryView(id="history")
        yield Static(id="answer", markup=False)  # PR titles and paths may contain [ ]
        yield Input(placeholder=f"Type a command: {', '.join(USAGE.values())}")

    async def on_mount(self):
        self.check_commands()
        self.prs = {}
        self.pending = None  # (on_yes, cancelled) while a question waits for its answer
        table = self.query_one(DataTable)
        table.add_columns("#", "Title", "Checks")
        table.can_focus = False
        self.show(table)
        self.query_one(Input).focus()
        self.show_list()

    def check_commands(self):
        """Stop at start if a command in USAGE has no command_<name> method."""
        missing = [name for name in USAGE if not hasattr(self, f"command_{name}")]
        if missing:
            raise RuntimeError(f"No command_ method for: {', '.join(missing)}")

    def action_move_cursor(self, rows):
        """Choose a PR in the list, or scroll the PR details or the history when shown."""
        shown = self.shown_widget()
        table = self.query_one(DataTable)
        if shown is not table:
            shown.scroll_relative(y=rows, animate=False)
            return
        table.move_cursor(row=table.cursor_row + rows)

    def action_go_back(self):
        """Cancel the question asked, and go back to the list from the PR details or the history."""
        _, cancelled = self.pending or (None, "")
        if cancelled:
            self.answer(cancelled)
        if self.shown_widget() is not self.query_one(DataTable):
            self.show_list(cancelled)

    async def on_input_submitted(self, event: Input.Submitted):
        """Run the typed command, or answer the question asked."""
        event.input.value = ""
        if self.pending:
            on_yes, cancelled = self.pending
            if event.value.strip().lower() == "yes":
                self.answer("")  # take the question away, so a second yes cannot answer the next one
                on_yes()
            else:
                self.answer(cancelled)
            return
        if not event.value.strip():
            return
        try:
            command = parse_command(event.value)
        except ValueError as error:
            self.answer(str(error))
            return
        await getattr(self, f"command_{command.name}")(command)

    async def command_list(self, _):
        self.show_list()

    async def command_view(self, command):
        self.view_pr(command.number)

    async def command_open(self, command):
        self.open_pr(command.number)

    async def command_merge(self, command):
        self.merge_pr(command.number)

    async def command_cleanup(self, command):
        self.cleanup_pr(command.number)

    async def command_history(self, _):
        self.show_history()

    async def command_exit(self, _):
        self.app.exit()

    def answer(self, text):
        """Show a message. It replaces any question asked, so that question is dropped."""
        self.query_one("#answer").update(text)
        self.pending = None

    def ask(self, question, on_yes, cancelled):
        """Ask a question ending in (yes/no) and remember what to do on yes."""
        self.answer(f"{question} (yes/no)")
        self.pending = (on_yes, cancelled)

    @work(exclusive=True, group="command")
    async def show_list(self, status_message=""):
        """R1: get the open PRs and show them, or show why they cannot be shown."""
        self.answer(await self.load_list() or status_message)

    async def load_list(self):
        """Get the open PRs and show them. Return why they cannot be shown, or an empty string."""
        table = self.query_one(DataTable)
        self.show(table)
        table.loading = True
        try:
            prs = await asyncio.to_thread(pull_requests.list_open)
            reason = "" if prs else await self.no_prs_message()
        except GhError as error:
            prs, reason = [], str(error)
        finally:
            table.loading = False
        self.fill_table(prs)
        return reason

    async def no_prs_message(self):
        repo = await asyncio.to_thread(pull_requests.repo_name)
        return f"No open pull requests in {repo}"

    def fill_table(self, prs):
        table = self.query_one(DataTable)
        table.clear()
        self.prs = {pr.number: pr for pr in prs}
        for pr in prs:
            table.add_row(f"#{pr.number}", pr.title, pr.status, key=str(pr.number))
        table.display = bool(prs)

    def show(self, widget):
        """Show one of the list, the PR details or the history, and hide the others."""
        for view in (self.query_one(DataTable), self.query_one(PRDetails), self.query_one(HistoryView)):
            view.display = view is widget

    def shown_widget(self):
        """The list, the PR details or the history, whichever is shown now."""
        for view in (self.query_one(PRDetails), self.query_one(HistoryView)):
            if view.display:
                return view
        return self.query_one(DataTable)

    def chosen_number(self):
        """The PR shown in the details, or the PR chosen in the list."""
        details = self.query_one(PRDetails)
        if details.display:
            return details.pr.number
        table = self.query_one(DataTable)
        if not self.prs or not table.display:
            return None
        return int(table.coordinate_to_cell_key(table.cursor_coordinate).row_key.value)

    @work(exclusive=True, group="command")
    async def view_pr(self, number):
        """R2: get the typed or chosen PR again and show its details."""
        number = number or self.chosen_number()
        if number is None:
            self.answer("Please enter a PR number")
            return
        shown = self.shown_widget()
        shown.loading = True
        try:
            pr = await asyncio.to_thread(pull_requests.get_pr, number)
        except GhError as error:
            self.answer(str(error))
            return
        finally:
            shown.loading = False
        details = self.query_one(PRDetails)
        details.show_pr(pr)
        self.show(details)
        self.answer("")

    @work
    async def open_pr(self, number):
        """R3: open the typed PR, or the chosen one."""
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

    @work(exclusive=True, group="command")
    async def merge_pr(self, number):
        """R4: check that a PR can be merged and ask the user to confirm."""
        number = number or self.chosen_number()
        if number is None:
            self.answer("Please enter a PR number")
            return
        shown = self.shown_widget()
        shown.loading = True
        try:
            pr = await asyncio.to_thread(pull_requests.get_pr, number)
        except GhError as error:
            self.answer(str(error))
            return
        finally:
            shown.loading = False
        reason = merge.check_mergeable(pr)
        if reason:
            self.answer(reason)
            return
        self.ask(f"Merge PR #{pr.number} ({pr.title})?", lambda: self.confirm_merge(pr), "Merge cancelled")

    @work(exclusive=True, group="command")
    async def confirm_merge(self, pr):
        """R4, R5: merge the confirmed PR, refresh the list, and offer to clean up."""
        shown = self.shown_widget()
        shown.loading = True
        try:
            message = await asyncio.to_thread(merge.merge_pr, pr)
        except GhError as error:
            self.answer(str(error))
            return
        finally:
            shown.loading = False
        self.answer(message)  # shown at once, in case another command cancels the rest
        reason = await self.load_list()
        table = self.query_one(DataTable)
        table.loading = True
        try:
            await self.ask_cleanup(pr.number, lines(message, reason))
        finally:
            table.loading = False

    @work(exclusive=True, group="command")
    async def cleanup_pr(self, number):
        """R5: check that the PR can be cleaned up and ask the user to confirm."""
        if number is None:
            self.answer("Please enter a PR number")
            return
        shown = self.shown_widget()
        shown.loading = True
        try:
            await self.ask_cleanup(number)
        finally:
            shown.loading = False

    async def ask_cleanup(self, number, above=""):
        """Ask to delete the branch and worktree of a PR, under a message if there is one.

        When there is a message above (after a merge), show only it if the PR has no local branch.
        """
        try:
            plan = await asyncio.to_thread(cleanup.plan_cleanup, number)
        except cleanup.NothingToCleanUp as error:
            self.answer(above or str(error))
            return
        except GhError as error:
            self.answer(lines(above, str(error)))
            return
        self.ask(lines(above, f"Delete {plan.targets}?"), lambda: self.confirm_cleanup(plan), "Clean up cancelled")

    @work(exclusive=True, group="command")
    async def confirm_cleanup(self, plan):
        """R5: delete the branch and worktree of the confirmed PR, and record it in history."""
        shown = self.shown_widget()
        shown.loading = True
        try:
            message = await asyncio.to_thread(cleanup.run_cleanup, plan)
        except GhError as error:
            message = str(error)
        finally:
            shown.loading = False
        self.answer(message)

    @work(exclusive=True, group="command")
    async def show_history(self):
        """R6: show the merges and clean-ups of this repository in place of the list."""
        shown = self.shown_widget()
        shown.loading = True
        try:
            repo = await asyncio.to_thread(pull_requests.repo_name)
            rows = await asyncio.to_thread(history.read_actions, repo)
        except (GhError, history.HistoryError) as error:
            self.answer(str(error))
            return
        finally:
            shown.loading = False
        if not rows:
            self.answer("No merges or clean-ups yet")
            return
        view = self.query_one(HistoryView)
        view.show_rows(rows)
        self.show(view)
        self.answer("")


def lines(*texts):
    """Join the lines of the texts, without empty or repeated lines."""
    return "\n".join(dict.fromkeys(line for text in texts for line in text.splitlines() if line))
