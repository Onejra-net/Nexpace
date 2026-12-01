"""
Quill editor JavaScript integration management.

Runs JavaScript helpers inside the Quill web view to update the placeholder,
replace or insert HTML, and read or cut selected text.
"""

import json

from ..localization import tr


class NotesScriptManager:
    """Executes Quill editor operations via JavaScript in the web view"""

    def __init__(self, web_view):
        self.web_view = web_view

    def update_placeholder(self):
        """Set Quill's placeholder to the active translation, retrying if needed"""
        placeholder = json.dumps(
            tr("write_your_notes")
        )

        # Quill may still be mounting when language changes or view initializes
        js = f"""
        (function() {{
            const placeholderText = {placeholder};

            let attempts = 0;
            const maxAttempts = 40;

            function applyPlaceholder() {{
                if (
                    typeof quill !== 'undefined' &&
                    quill.root
                ) {{
                    quill.root.setAttribute(
                        'data-placeholder',
                        placeholderText
                    );
                    return;
                }}

                if (attempts < maxAttempts) {{
                    attempts++;
                    setTimeout(
                        applyPlaceholder,
                        50
                    );
                }}
            }}

            applyPlaceholder();
        }})();
        """

        self.web_view.page().runJavaScript(js)

    def set_html(self, html_content):
        """Replace the Quill document HTML and refresh character/word counters"""
        safe_html = json.dumps(
            html_content or ""
        )

        js = f"""
        quill.clipboard.dangerouslyPasteHTML(
            {safe_html}
        );

        updateStats();
        """

        self.web_view.page().runJavaScript(js)

    def get_selected_text(self, callback):
        """Fetch the currently selected plain text from Quill via callback"""
        js = """
        (function() {
            let range = quill.getSelection();

            if (!range || range.length === 0) {
                return "";
            }

            return quill.getText(
                range.index,
                range.length
            );
        })();
        """

        self.web_view.page().runJavaScript(
            js,
            callback,
        )

    def cut_selected_text(self, callback):
        """Delete the active Quill selection and pass the removed text to callback"""
        js = """
        (function() {
            let range = quill.getSelection();

            if (!range || range.length === 0) {
                return "";
            }

            let text = quill.getText(
                range.index,
                range.length
            );

            quill.deleteText(
                range.index,
                range.length
            );

            return text;
        })();
        """

        self.web_view.page().runJavaScript(
            js,
            callback,
        )

    def paste_html(self, html_content):
        """Insert HTML at the cursor, or at the end of the editor if unfocused"""
        safe_content = json.dumps(
            html_content or ""
        )

        js = f"""
        (function() {{
            let range = quill.getSelection();

            # Fall back to end of document when the editor has no active selection range
            let index =
                range
                    ? range.index
                    : quill.getLength();

            quill.clipboard.dangerouslyPasteHTML(
                index,
                {safe_content}
            );
        }})();
        """

        self.web_view.page().runJavaScript(js)