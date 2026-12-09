"""Workable (jobs.workable.com): global search across every company that uses Workable."""

from __future__ import annotations

from datetime import datetime

from ..classify import WORK_MODE
from ..models import Job
from ..text import strip_html
from ._common import get_json, log

API = "https://jobs.workable.com/api/v1/jobs"


def parse(x: dict) -> Job:
    loc = x.get("location") or {}
    places = [p for p in (x.get("locations") or []) if p and p != "TELECOMMUTE"]
    created = x.get("created")
    desc = " ".join(strip_html(x.get(k)) for k in ("description", "requirementsSection") if x.get(k))
    return Job(
        source="workable",
        id=x.get("id", ""),
        title=x.get("title", ""),
        company=(x.get("company") or {}).get("title", ""),
        url=x.get("url", ""),
        description=desc,
        location=", ".join(p for p in [loc.get("city"), loc.get("countryName")] if p) or ", ".join(places),
        countries=places or ([loc["countryName"]] if loc.get("countryName") else []),
        modality=WORK_MODE.get((x.get("workplace") or "").lower(), "unknown"),
        posted_at=datetime.fromisoformat(created.replace("Z", "+00:00")) if created else None,
        lang=x.get("language"),
    )


def fetch(queries: list[str], locations: list[str] | None = None, pages: int = 1) -> list[Job]:
    jobs: list[Job] = []
    for q in queries:
        for loc in (locations or [None]):
            token = None
            for _ in range(pages):
                params = {"query": q}
                if loc:
                    params["location"] = loc
                if token:
                    params["pageToken"] = token
                try:
                    data = get_json(API, params)
                except Exception as e:
                    log.warning("workable '%s' failed: %s", q, e)
                    break
                jobs += [parse(x) for x in data.get("jobs", [])]
                token = data.get("nextPageToken")
                if not token:
                    break
    return jobs
