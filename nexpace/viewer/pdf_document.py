"""
PDF document loader.

Reads raw PDF bytes from disk for the viewer.
"""

from pathlib import Path


class PdfDocumentLoader:
    """Loads PDF files as raw bytes"""

    @staticmethod
    def read_bytes(path):
        """Return the raw bytes of the PDF at path"""
        return Path(path).read_bytes()