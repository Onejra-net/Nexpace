"""
Quill notes editor WebEngine configuration.

Configures the QWebEngineView for the Quill notes editor, builds its dark-themed
HTML/CSS/JS document, and bridges character/word counts and HTML edits to Qt.
"""

import json

from PySide6.QtCore import Qt, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView

from ..localization import tr
from ..web_engine import DebugWebEnginePage


class NotesWebView(QWebEngineView):
    QUILL_URL = "https://cdn.jsdelivr.net"

    def __init__(self, parent=None):
        super().__init__(parent)

        self.notes_page = DebugWebEnginePage(self)
        self.setPage(self.notes_page)

        # Handled by NotesContextMenu so we can add prompt and PDF text actions
        self.setContextMenuPolicy(Qt.CustomContextMenu)

    @staticmethod
    def quill_html():
        """Build the self-contained HTML page with Quill, dark styling, and bridge hooks"""
        placeholder = tr("write_your_notes")

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">

            <link
                href="https://cdn.jsdelivr.net/npm/quill@2.0.2/dist/quill.snow.css"
                rel="stylesheet"
            />

            <script
                src="https://cdn.jsdelivr.net/npm/quill@2.0.2/dist/quill.js">
            </script>

            <style>
                body, html {{
                    margin: 0;
                    padding: 0;
                    height: 100%;
                    font-family: system-ui, -apple-system, sans-serif;
                    background-color: #1e1e1e;
                    color: #d4d4d4;
                }}

                /* Leave room for the 42px Snow toolbar above the editor pane */
                #editor-container {{
                    height: calc(100% - 42px);
                    background-color: #1e1e1e;
                }}

                .ql-container {{
                    border: none !important;
                    font-size: 14px;
                    color: #d4d4d4;
                    background-color: #1e1e1e;
                }}

                .ql-toolbar.ql-snow {{
                    border: none !important;
                    border-bottom: 1px solid #2d2d2d !important;
                    background-color: #252526;
                }}

                .ql-snow .ql-stroke {{
                    stroke: #cccccc !important;
                }}

                .ql-snow .ql-fill {{
                    fill: #cccccc !important;
                }}

                .ql-snow .ql-picker {{
                    color: #cccccc !important;
                }}

                .ql-snow .ql-picker-options {{
                    background-color: #252526 !important;
                    border-color: #3c3c3c !important;
                }}

                .ql-snow button:hover .ql-stroke,
                .ql-snow button.ql-active .ql-stroke {{
                    stroke: #007acc !important;
                }}

                .ql-snow button:hover .ql-fill,
                .ql-snow button.ql-active .ql-fill {{
                    fill: #007acc !important;
                }}

                .ql-editor.ql-blank::before {{
                    color: #6e6e6e !important;
                    font-style: italic;
                }}

                ::-webkit-scrollbar {{
                    width: 10px;
                    height: 10px;
                }}

                ::-webkit-scrollbar-track {{
                    background: #1e1e1e !important;
                }}

                ::-webkit-scrollbar-thumb {{
                    background: #424242 !important;
                    border-radius: 5px;
                }}

                ::-webkit-scrollbar-thumb:hover {{
                    background: #4f4f4f !important;
                }}
            </style>
        </head>

        <body>
            <div id="editor-container"></div>

            <script>
                const quill = new Quill(
                    '#editor-container',
                    {{
                        theme: 'snow',
                        placeholder: {json.dumps(placeholder)},

                        modules: {{
                            toolbar: [
                                [{{ 'header': [1, 2, 3, false] }}],
                                [
                                    'bold',
                                    'italic',
                                    'underline',
                                    'strike'
                                ],
                                [
                                    {{ 'color': [] }},
                                    {{ 'background': [] }}
                                ],
                                [
                                    {{ 'list': 'ordered' }},
                                    {{ 'list': 'bullet' }}
                                ],
                                ['clean']
                            ]
                        }}
                    }}
                );

                function updateStats() {{
                    const text = quill.getText().trim();
                    const charCount = text.length;
                    const wordCount =
                        text === ""
                            ? 0
                            : text.split(/\\s+/).length;

                    // URL fragment updates trigger QWebEngineView.urlChanged without reloading
                    window.location.hash =
                        "stats:" +
                        charCount +
                        ":" +
                        wordCount;
                }}

                quill.on('text-change', function() {{
                    const html = quill.root.innerHTML;

                    updateStats();

                    // Quill uses <p><br></p> for an empty paragraph; normalize that to EMPTY
                    if (
                        html === '<p><br></p>' ||
                        html === ''
                    ) {{
                        document.title =
                            "QUILL_HTML_URI:EMPTY";
                    }} else {{
                        // URI-encode HTML in document.title so NotesNavigation can read it
                        document.title =
                            "QUILL_HTML_URI:" +
                            encodeURIComponent(html);
                    }}
                }});
            </script>
        </body>
        </html>
        """

    def load_editor(self):
        """Load the Quill editor HTML with QUILL_URL as its base URL"""
        # Pass QUILL_URL as baseUrl so relative/CDN assets resolve cleanly
        self.setHtml(
            self.quill_html(),
            QUrl(self.QUILL_URL),
        )