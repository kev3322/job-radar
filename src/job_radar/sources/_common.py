"""Helpers shared by the sources."""

from __future__ import annotations

import html
import logging
from datetime import datetime, timezone

import requests

from ..text import normalize, strip_html

log = logging.getLogger("job_radar.sources")
UA = {"User-Agent": "job-radar/0.3 (+https://github.com/topics/job-radar)"}


def get_json(url: str, params: dict | None = None, session: requests.Session | None = None):
    s = session or requests
    r = s.get(url, params=params, headers=UA, timeout=30)
    r.raise_for_status()
    return r.json()


def html_text(raw: str | None) -> str:
    """HTML (sometimes escaped twice, as in Greenhouse) -> plain text."""
    return strip_html(html.unescape(raw or ""))


def from_epoch(ts) -> datetime | None:
    if not ts:
        return None
    ts = float(ts)
    if ts > 1e12:  # milliseconds
        ts /= 1000
    return datetime.fromtimestamp(ts, tz=timezone.utc)


def matches_any(title: str, keywords: list[str] | None) -> bool:
    """For sources without search (company boards): filter by words in the title."""
    if not keywords:
        return True
    t = normalize(title)
    return any(normalize(k) in t for k in keywords)


def summarize_places(places: list[str], limit: int = 4) -> str:
    places = [p for p in places if p]
    if len(places) <= limit:
        return ", ".join(places)
    return f"{', '.join(places[:limit])} and {len(places) - limit} more"
