"""Jobgether (jobgether.com): remote jobs. Public API, no key (max 25 per page).
It does not return the full description, so the score relies on title and job functions.
Docs: https://jobgether.com/developers
"""

from __future__ import annotations

import re
from datetime import datetime

from ..classify import modality_from_text
from ..models import Job
from ._common import get_json, log

API = "https://jobgether.com/api/v1/jobs"


def _salary(text: str | None):
    m = re.match(r"\s*([\d.]+)\s*-\s*([\d.]+)\s*([A-Z]{3})", text or "")
    if not m:
        return None, None, None
    return float(m.group(1)), float(m.group(2)), m.group(3)


def parse(x: dict) -> Job:
    lo, hi, cur = _salary(x.get("salaryRange"))
    loc = x.get("location") or ""
    posted = x.get("postedAt")
    return Job(
        source="jobgether",
        id=str(x.get("id")),
        title=x.get("title", ""),
        company=x.get("company", ""),
        url=x.get("url", ""),
        description=" ".join([*(x.get("jobFunctions") or []), x.get("experience") or ""]),
        location=loc,
        countries=[p.strip() for p in loc.split(",") if p.strip()],
        modality=modality_from_text(x.get("remote") or "", is_remote="remote" in (x.get("remote") or "").lower()),
        salary_min=lo, salary_max=hi, salary_currency=cur, salary_period="year" if cur else None,
        posted_at=datetime.fromisoformat(posted.replace("Z", "+00:00")) if posted else None,
    )


def fetch(queries: list[str], locations: list[str] | None = None, pages: int = 1) -> list[Job]:
    jobs: list[Job] = []
    for q in queries:
        for page in range(1, pages + 1):
            params = {"keyword": q, "limit": 25, "page": page, "sort": "date"}
            if locations:
                params["locations"] = ",".join(locations)
            try:
                jobs += [parse(x) for x in get_json(API, params).get("jobs", [])]
            except Exception as e:
                log.warning("jobgether '%s' failed: %s", q, e)
                break
    return jobs
