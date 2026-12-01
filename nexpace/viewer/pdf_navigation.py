"""
PDF.js page navigation and state tracking.

Listens to document title updates from PDF.js, tracks the active page
and total page count, updates the status bar, and emits page changes.
"""

from PySide6.QtCore import QObject, Signal


class PdfNavigation(QObject):
    """Tracks current and total PDF pages reported by the PDF.js bridge"""

    # Emits zero-based page index when the active page or page count changes
    pageChanged = Signal(int)

    def __init__(
        self,
        web_view,
        status_label,
        translator,
        get_file_name,
    ):
        super().__init__(web_view)

        self.web_view = web_view
        self.status_label = status_label
        self.tr = translator
        self.get_file_name = get_file_name

        # Zero-based active page index and total page count for the current PDF
        self._current_page = 0
        self._page_count = 0

        # PDF.js signals page updates by writing to document.title
        self.web_view.titleChanged.connect(
            self._on_title_changed
        )

    def reset(self):
        """Reset tracked page numbers before opening a new PDF"""
        self._current_page = 0
        self._page_count = 0

    def current_page(self):
        """Return the active zero-based page index"""
        return self._current_page

    def _on_title_changed(self, title):
        """Parse QTPDF_PAGE:<page>:<total> titles"""
        if not title.startswith("QTPDF_PAGE:"):
            return

        parts = title.split(":")

        if len(parts) < 3:
            return

        try:
            # PDF.js reports a 1-based page number
            page_num = int(parts[1])
            total_pages = int(parts[2])
        except ValueError:
            return

        page_index = max(
            0,
            page_num - 1,
        )

        if (
            page_index == self._current_page
            and total_pages == self._page_count
        ):
            return

        self._current_page = page_index
        self._page_count = total_pages

        self.status_label.setText(
            self.tr(
                "pdf.page_count",
                pdf_name=self.get_file_name(),
                page_num=page_num,
                total_pages=total_pages,
            )
        )

        self.pageChanged.emit(page_index)