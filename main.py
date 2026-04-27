from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Footer, Header, Markdown,Tab, Tabs, ContentSwitcher

from components.scripts.scripts import Scripts

class AppTabs(Tabs):
    def __init__(self):
        super().__init__(
            Tab("Home", id="home"),
            Tab("Scripts", id="scripts"),
        )

    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:
        if event.tab:
            pages = self.app.query_one("#pages")
            pages.current = event.tab.id

HOME_MKD="""# AutomacoesDev
Automacao de processos para devs
"""
class Home(Vertical):
    def compose(self) -> ComposeResult:
        yield Markdown(HOME_MKD)

class AutomacoesDev(App):
    CSS_PATH = ["main.tcss", 
                "components/scripts/scripts.tcss",
                "components/scripts/confirm_modal/confirm_modal.tcss"]
    BINDINGS = [("d", "toggle_dark", "Toggle dark mode")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()
        yield AppTabs()
        with ContentSwitcher(initial="home", id="pages"):
            yield Home(id = "home")
            yield Scripts(id = "scripts")

    def action_toggle_dark(self) -> None:
        self.theme = (
            "textual-dark" if self.theme == "textual-light" else "textual-light"
        )

if __name__ == "__main__":
    app = AutomacoesDev()
    app.run()