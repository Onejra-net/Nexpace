"""
Browser JavaScript injection management.

Registers the scrollbar styling script as a persistent QWebEngineScript and
re-runs it after successful page loads.
"""

from PySide6.QtWebEngineCore import QWebEngineScript

from .scripts.scrollbar_script import SCROLLBAR_SCRIPT


class BrowserScriptManager:
    """Manages persistent and post-load JavaScript injection for a browser page"""

    def __init__(self, web_page):
        self.web_page = web_page

    def install_global_script(self):
        """Register SCROLLBAR_SCRIPT to run automatically on document ready"""
        script = QWebEngineScript()

        script.setName("GlobalInjections")
        script.setSourceCode(
            SCROLLBAR_SCRIPT
        )
        script.setInjectionPoint(
            QWebEngineScript.InjectionPoint.DocumentReady
        )
        script.setWorldId(
            QWebEngineScript.ScriptWorldId.MainWorld
        )
        script.setRunsOnSubFrames(True)

        self.web_page.scripts().insert(script)

    def inject_on_load_finished(self, ok):
        """Run SCROLLBAR_SCRIPT again once a page finishes loading cleanly"""
        if not ok:
            return

        self.web_page.runJavaScript(
            SCROLLBAR_SCRIPT
        )