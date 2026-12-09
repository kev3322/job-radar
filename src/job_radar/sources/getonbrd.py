"""Get on Board (getonbrd.com): Latin American tech job board with a public API.

Salaries in monthly USD; includes work mode, countries and posting language.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import requests

from ..classify import modality_from_getonbrd
from ..models import Job
from ..text import strip_html

API = "https://www.getonbrd.com/api/v0/search/jobs"
log = logging.getLogger(__name__)


def parse(item: dict) -> Job:
    a = item["attributes"]
    company = ((a.get("company") or {}).get("data") or {}).get("attributes", {}).get("name", "")
    description = " ".join(
        strip_html(a.get(k)) for k in ("description", "functions", "desirable") if a.get(k)
    )
    published = a.get("published_at")
    return Job(
        source="getonbrd",
        id=item["id"],
        title=a.get("title", ""),
        company=company,
        url=(item.get("links") or {}).get("public_url", f"https://www.getonbrd.com/jobs/{item['id']}"),
        description=description,
        location=", ".join(a.get("countries") or []),
        countries=list(a.get("countries") or []),
        modality=modality_from_getonbrd(bool(a.get("remote")), a.get("remote_modality")),
        salary_min=a.get("min_salary"),
        salary_max=a.get("max_salary"),
        salary_currency="USD" if (a.get("min_salary") or a.get("max_salary")) else None,
        salary_period="month",
        posted_at=datetime.fromtimestamp(published, tz=timezone.utc) if published else None,
        lang=a.get("lang"),
    )


def fetch(queries: list[str], per_query: int = 50, session: requests.Session | None = None) -> list[Job]:
    s = session or requests.Session()
    jobs: list[Job] = []
    for q in queries:
        try:
            r = s.get(API, params={"query": q, "per_page": per_query, "expand": '["company"]'}, timeout=30)
            r.raise_for_status()
            jobs += [parse(it) for it in r.json().get("data", [])]
        except Exception as e:  # one failing query never stops the rest
            log.warning("getonbrd '%s' failed: %s", q, e)
    return jobs
