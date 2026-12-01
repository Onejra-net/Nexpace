"""
Quill-based notes editor facade.

Wraps the Quill web view, status bar, navigation/stats,
and context menu into a single notes widget.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QWidget,
)

from .localization import tr
from .notes.notes_context_menu import NotesContextMenu
from .notes.notes_navigation import NotesNavigation
from .notes.notes_scripts import NotesScriptManager
from .notes.notes_web_view import NotesWebView


class WebNotesEditor(QWidget):
    """Main notes editor widget backed by Quill"""

    # Emits (char_count, word_count) whenever note stats update
    statsChanged = Signal(int, int)

    def __init__(self, main_window, parent=None):
        super().__init__(parent)

        # Needed by the context menu (e.g. actions/dialogs tied to the main window)
        self.main_window = main_window

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.view = NotesWebView(self)
        self.notepad_statusbar = QLabel(tr("chars_words_zero"))
        self.notepad_statusbar.setStyleSheet(
            """
            QLabel {
                background-color: #252526;
                color: #888888;
                padding: 4px 10px;
                font-size: 11px;
                border-top: 1px solid #2d2d2d;
            }
            """
        )

        layout.addWidget(self.view, 1)
        layout.addWidget(self.notepad_statusbar, 0)

        self.scripts = NotesScriptManager(self.view)
        self.navigation = NotesNavigation(
            self.view,
            self.notepad_statusbar,
            tr,
        )
        self.context_menu = NotesContextMenu(
            self.view,
            self.scripts,
            self.main_window,
        )

        self.navigation.statsChanged.connect(self.statsChanged.emit)
        self.view.loadFinished.connect(self._on_page_loaded)
        self.view.customContextMenuRequested.connect(self.context_menu.show)
        self.view.loadFinished.connect(self._on_notes_page_loaded)

        self.view.load_editor()

    def _on_notes_page_loaded(self, ok):
        """Refresh the placeholder after the notes page finishes loading"""
        if ok:
            self.scripts.update_placeholder()

    def _on_page_loaded(self, ok):
        """Set the initial editor placeholder once the page loads"""
        if ok:
            self.scripts.update_placeholder()

    def update_placeholder(self):
        """Apply the placeholder translation for the current UI language"""
        self.scripts.update_placeholder()

    def setHtml(self, html_content):
        """Push HTML into Quill and keep the local cache in sync"""
        self.scripts.set_html(html_content)
        # Keep the cached copy aligned so synchronous reads stay current
        self.navigation._cached_html = html_content or ""

    def getHtmlSync(self):
        """Return the last cached HTML without round-tripping to JS"""
        return self.navigation.cached_html()