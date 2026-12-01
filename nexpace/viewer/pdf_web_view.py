"""
PDF.js web view configuration.

Sets up the QWebEngineView, remote/file access flags, empty placeholder
screen, and navigation to the hosted PDF.js viewer.
"""

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView

from ..localization import tr
from ..web_engine import DebugWebEnginePage


class PdfWebView(QWebEngineView):
    """WebEngine view configured to host the PDF.js viewer"""

    VIEWER_URL = (
        "https://mozilla.github.io/"
        "pdf.js/legacy/web/viewer.html"
    )

    def __init__(self, parent=None):
        super().__init__(parent)

        self.pdfjs_page = DebugWebEnginePage(self)
        self.setPage(self.pdfjs_page)

        self.setStyleSheet(
            "QWebEngineView { border: none; }"
        )

        # Needed because the initial empty page is loaded via setHtml before hitting VIEWER_URL
        settings = self.settings()
        settings.setAttribute(
            QWebEngineSettings.WebAttribute
            .LocalContentCanAccessRemoteUrls,
            True,
        )
        settings.setAttribute(
            QWebEngineSettings.WebAttribute
            .LocalContentCanAccessFileUrls,
            True,
        )

        self.setHtml(
            self.empty_html()
        )

    @staticmethod
    def empty_html():
        """Return localized dark placeholder HTML before any PDF is loaded"""
        return f"""
        <html>
        <body style='
            background-color:#1e1e1e;
            color:#888888;
            display:flex;
            justify-content:center;
            align-items:center;
            height:100vh;
            margin:0;
            font-family:
                system-ui,
                -apple-system,
                sans-serif;
        '>
            <div style='text-align:center;'>
                <h2 style='
                    color:#aaaaaa;
                    font-weight:normal;
                '>
                    {tr("no_document_open")}
                </h2>

                <p style='font-size:14px;'>
                    {tr("use_file_open_pdf_to_start")}
                </p>
            </div>
        </body>
        </html>
        """

    def is_viewer_url(self):
        """Return True when the view is pointing at the PDF.js viewer URL"""
        return (
            self.url().toString()
            == self.VIEWER_URL
        )

    def load_viewer(self):
        """Load the PDF.js viewer page in the web view"""
        self.setUrl(
            QUrl(self.VIEWER_URL)
        )