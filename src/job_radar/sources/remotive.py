"""Remotive (remotive.com): 100% remote jobs, free public API."""

from __future__ import annotations

import logging
from datetime import datetime

import requests

from ..models import Job
from ..text import strip_html

API = "https://remotive.com/api/remote-jobs"
log = logging.getLogger(__name__)


def parse(item: dict) -> Job:
    posted = item.get("publication_date")
    location = item.get("candidate_required_location") or ""
    return Job(
        source="remotive",
        id=str(item["id"]),
        title=item.get("title", ""),
        company=item.get("company_name", ""),
        url=item.get("url", ""),
        description=strip_html(item.get("description")),
        location=location,
        countries=[c.strip() for c in location.split(",") if c.strip()],
        modality="remote",
        posted_at=datetime.fromisoformat(posted) if posted else None,
        lang="en",
    )


def fetch(queries: list[str], per_query: int = 50, session: requests.Session | None = None) -> list[Job]:
    s = session or requests.Session()
    jobs: list[Job] = []
    for q in queries:
        try:
            r = s.get(API, params={"search": q, "limit": per_query}, timeout=30)
            r.raise_for_status()
            jobs += [parse(it) for it in r.json().get("jobs", [])]
        except Exception as e:
            log.warning("remotive '%s' failed: %s", q, e)
    return jobs
