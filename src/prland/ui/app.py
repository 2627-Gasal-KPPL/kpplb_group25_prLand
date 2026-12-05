"""The PRLand app. It starts on the list of PRs."""
from textual.app import App

from prland.ui.pr_list import PRListScreen


class PRLandApp(App):
    TITLE = "PRLand"

    def on_mount(self):
        self.push_screen(PRListScreen())
