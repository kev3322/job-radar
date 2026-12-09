"""Text helpers."""

from __future__ import annotations

import html
import re
import unicodedata

_TAG = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    text = _TAG.sub(" ", raw)
    return _SPACES.sub(" ", html.unescape(text)).strip()


def normalize(text: str | None) -> str:
    """Lowercase without accents, for predictable comparisons."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower()


def contains_term(haystack_norm: str, term: str) -> bool:
    """Does `term` appear as a whole word? Handles terms like 'c#', 'node.js' or '.net'."""
    t = re.escape(normalize(term))
    return re.search(rf"(?<![a-z0-9]){t}(?![a-z0-9])", haystack_norm) is not None
