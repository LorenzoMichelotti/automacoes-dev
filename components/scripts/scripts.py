import json
import os
import uuid
import pyperclip

from components.scripts.confirm_modal.confirm_modal import ConfirmModal
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (
    Button, ListView, ListItem,
    Label, Input, TextArea
)
from textual.reactive import reactive


# -----------------------------
# STORAGE LAYER
# -----------------------------
class ScriptStore:
    def __init__(self, file_path="scripts.json"):
        self.file_path = file_path
        self.scripts = []
        self.load()

    def load(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r", encoding="utf-8") as f:
                self.scripts = json.load(f)
        else:
            self.scripts = []

    def save(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.scripts, f, indent=2)

    def copy(self, item):
        script_id = getattr(item, "script_id", None)
        script = self.get(script_id)
        if not script: return False
        pyperclip.copy(script["content"])
        return script

    def create(self):
        script = {
            "id": str(uuid.uuid4()),
            "title": "Untitled",
            "content": ""
        }
        self.scripts.append(script)
        self.save()
        return script

    def update(self, script_id, title, content):
        for s in self.scripts:
            if s["id"] == script_id:
                s["title"] = title
                s["content"] = content
        self.save()

    def delete(self, script_id):
        self.scripts = [s for s in self.scripts if s["id"] != script_id]
        self.save()

    def get(self, script_id):
        return next((s for s in self.scripts if s["id"] == script_id), None)


class ScriptList(ListView):
    pass

# -----------------------------
# MAIN APP
# -----------------------------
class Scripts(Vertical):
    current_script_id = reactive(None)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.store = ScriptStore()

    # -----------------------------
    # UI
    # -----------------------------
    def compose(self) -> ComposeResult:
        with Horizontal(id="scriptscontainer"):
            # SIDEBAR
            with Vertical(id="sidebar"):
                yield Input(placeholder="Search...", id="search")
                with VerticalScroll(id="list-container", can_focus=False):
                    self.list_view = ScriptList(id = "list")
                    yield self.list_view
                yield Button("➕ Novo", id="new")
                yield Button("🗑️ Deletar", id="delete")
                yield Button("📋 Copiar", id="copy")

            # EDITOR
            with Vertical(id="editor"):
                self.title_input = Input(placeholder="Title", id="title")
                yield self.title_input

                self.editor = TextArea(language="sql")
                yield self.editor

                yield Button("💾 Save", id="save")

    # -----------------------------
    # LOAD LIST
    # -----------------------------
    def on_mount(self):
        self.refresh_list()

    def refresh_list(self, filter_text=""):
        self.list_view.clear()

        for script in self.store.scripts:
            if filter_text.lower() in script["title"].lower():
                item = ListItem(Label(script["title"]))
                item.script_id = script["id"]
                self.list_view.append(item)

    # -----------------------------
    # EVENTS
    # -----------------------------
    def on_input_changed(self, event: Input.Changed):
        if event.input.id == "search":
            self.refresh_list(event.value)

    def on_list_view_selected(self, event: ListView.Selected):
        self.select_item(event)


    def on_list_view_highlighted(self, event: ListView.Selected):
        self.select_item(event)

    def select_item(self, event: ListView.Selected):
        item = event.item
        script_id = getattr(item, "script_id", None)

        if not script_id:
            return

        script = self.store.get(script_id)
        if not script:
            return

        self.current_script_id = script_id
        self.title_input.value = script["title"]
        self.editor.text = script["content"]

    def on_button_pressed(self, event: Button.Pressed):
        btn = event.button.id

        if btn == "new":
            script = self.store.create()
            self.refresh_list()
            self.current_script_id = script["id"]

        elif btn == "save":
            if not self.current_script_id:
                return

            self.store.update(
                self.current_script_id,
                self.title_input.value,
                self.editor.text
            )
            self.refresh_list()
            self.notify("Script foi salvo!")

        elif btn == "delete":
            if not self.current_script_id:
                return

            def confirm_delete():
                self.store.delete(self.current_script_id)
                self.current_script_id = None
                self.title_input.value = ""
                self.editor.text = ""
                self.refresh_list()
                self.notify("Deleted!")

            self.app.push_screen(
                ConfirmModal(
                    "Are you sure you want to delete this script?",
                    on_confirm=confirm_delete
                )
            )

        elif btn == "copy":
            if not self.current_script_id:
                return

            script = self.store.get(self.current_script_id)
            if script:
                pyperclip.copy(script["content"])
                self.notify("Script copiado para a area de transferencia!")

    BINDINGS = [
        ("ctrl+s", "save", "Salvar"),
        ("space", "copyscript", "Copiar"),
    ]

    def action_save(self):
        self.on_button_pressed(
            Button.Pressed(Button("save", id="save"))
        )

    def action_copyscript(self):
        print(self.list_view.highlighted_child)
        item = self.list_view.highlighted_child
        script = self.store.copy(item)
        if script:
            self.notify(f"Copied '{script['title']}' to clipboard!")
