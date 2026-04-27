from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Label, Button

class ConfirmModal(ModalScreen[bool]):
    def __init__(self, message: str, on_confirm=None):
        super().__init__()
        self.message = message
        self.on_confirm = on_confirm

    def compose(self) -> ComposeResult:
        with Vertical(id="confirm-modal"):
            yield Label(self.message, id="confirm-label")

            with Horizontal(id="confirm-button-container"):
                yield Button("Cancel", id="cancel")
                yield Button("Confirm", id="confirm", variant="error")

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "confirm":
            if self.on_confirm:
                self.on_confirm()
            self.dismiss(True)

        elif event.button.id == "cancel":
            self.dismiss(False)