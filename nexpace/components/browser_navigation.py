"""
Browser navigation and state management.

Wires toolbar back, forward, and refresh buttons to the web view, keeps
the URL bar in sync, and enables/disables history buttons.
"""

from PySide6.QtCore import QUrl


class BrowserNavigation:
    """Connects browser toolbar controls to web view navigation and history"""

    def __init__(self, web_view, toolbar):
        self.web_view = web_view
        self.toolbar = toolbar

        self.toolbar.btn_back.clicked.connect(
            self.web_view.back
        )
        self.toolbar.btn_forward.clicked.connect(
            self.web_view.forward
        )
        self.toolbar.btn_refresh.clicked.connect(
            self.web_view.reload
        )

        self.web_view.urlChanged.connect(
            self._on_url_changed
        )

        self.update_buttons()

    def _on_url_changed(self, url):
        """Update the address bar text and refresh back/forward button states"""
        self.toolbar.url_bar.setText(
            url.toString()
        )
        self.update_buttons()

    def update_buttons(self, *_args):
        """Enable or disable back and forward buttons based on page history"""
        history = self.web_view.history()

        # *_args lets the slot connect directly to Qt signals with varying signatures
        self.toolbar.btn_back.setEnabled(
            history.canGoBack()
        )
        self.toolbar.btn_forward.setEnabled(
            history.canGoForward()
        )

    def open(self, url_str):
        """Load url_str in the browser view"""
        self.web_view.setUrl(
            QUrl(url_str)
        )