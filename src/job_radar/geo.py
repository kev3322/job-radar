"""Countries: ISO codes (pe, mx...) <-> names in English, Spanish and Portuguese."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .text import normalize


@lru_cache(maxsize=1)
def _table() -> dict[str, list[str]]:
    return json.loads((Path(__file__).with_name("countries.json")).read_text(encoding="utf-8"))


def expand(places: list[str]) -> str:
    """Normalized text with each place and, for ISO-2 codes, their names.

    ["mx", "Remote - Chile"] -> "mx mexico remote - chile"
    """
    t = _table()
    parts: list[str] = []
    for p in places:
        parts.append(p)
        code = p.strip().lower()
        if len(code) == 2 and code in t:
            parts += t[code]
    return normalize(" | ".join(parts))


def to_codes(names_or_codes: list[str]) -> list[str]:
    """["Perú", "mx", "Spain"] -> ["pe", "mx", "es"] (unknown values are dropped)."""
    t = _table()
    by_name = {normalize(n): code for code, names in t.items() for n in names}
    out = []
    for x in names_or_codes:
        k = x.strip().lower()
        if len(k) == 2 and k in t:
            out.append(k)
        elif normalize(x) in by_name:
            out.append(by_name[normalize(x)])
    return out
