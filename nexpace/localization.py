"""
Application localization and resource helpers.

Handles translation loading and lookup, active UI language state,
base path resolution (source vs. frozen app), and version reading.
"""

import json
import sys
from pathlib import Path


_TRANSLATIONS_FILE = Path(__file__).resolve().parent.parent / "translations.json"

# Fall back to an empty dict so missing or broken translation files don't crash startup
try:
    with _TRANSLATIONS_FILE.open("r", encoding="utf-8") as _translation_file:
        TRANSLATIONS = json.load(_translation_file)
except Exception:
    TRANSLATIONS = {}

CURRENT_LANGUAGE = "en"


def set_language(language):
    """Switch the active UI language if it is supported"""
    global CURRENT_LANGUAGE
    if language in ("pl", "en"):
        CURRENT_LANGUAGE = language


def tr(key, **kwargs):
    """Look up a translated string, fall back to Polish or the key, and format args"""
    entry = TRANSLATIONS.get(key, {})
    value = entry.get(CURRENT_LANGUAGE, entry.get("pl", key))

    try:
        return value.format(**kwargs)
    except (KeyError, IndexError, ValueError):
        # Return raw text if placeholders don't match or the value isn't a format string
        return value


def get_base_path():
    """Return the root directory for both source runs and frozen builds"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent


def get_app_version():
    """Read the version from version.txt, or fall back to a dev string"""
    version_file = get_base_path() / "version.txt"

    if version_file.exists():
        try:
            return version_file.read_text(encoding="utf-8").strip()
        except Exception:
            pass

    return "1.0.0-dev"