"""freehire (freehire.me): open aggregator with millions of jobs from company career pages
worldwide. Public API, no key needed for personal use (300 requests/min).
Native filters: countries (ISO-2), regions, work mode, seniority, recency...
Docs: https://freehire.me/docs/api
"""

from __future__ import annotations

from datetime import datetime

from ..classify import WORK_MODE
from ..geo import to_codes
from ..models import Job
from ._common import get_json, log, summarize_places

API = "https://freehire.me/api/v1/agent/jobs/search"


def parse(x: dict) -> Job:
    countries = x.get("countries") or []
    posted = x.get("posted_at") or x.get("created_at")
    lang = (x.get("enrichment") or {}).get("posting_language")
    return Job(
        source="freehire",
        id=x.get("public_slug") or x.get("external_id", ""),
        title=x.get("title", ""),
        company=x.get("company", ""),
        url=f"https://freehire.me/jobs/{x['public_slug']}" if x.get("public_slug") else (x.get("apply_url") or ""),
        description=(x.get("description") or "") + " " + " ".join(x.get("skills") or []),
        location=x.get("location") or summarize_places([c.upper() for c in countries]) or "",
        countries=countries,
        modality=WORK_MODE.get((x.get("work_mode") or "").lower(), "remote" if x.get("remote") else "unknown"),
        posted_at=datetime.fromisoformat(posted.replace("Z", "+00:00")) if posted else None,
        lang=lang,
    )


def fetch(queries: list[str], limit: int = 50, countries: list[str] | None = None,
          regions: list[str] | None = None, work_mode: list[str] | None = None,
          seniority: list[str] | None = None, posted_within_days: int | None = 3,
          extra: dict | None = None) -> list[Job]:
    """`countries` takes names or codes ("Perú", "mx"); `regions`: latam, eu, north_america, global..."""
    params: dict = {"limit": min(limit, 100), "description_format": "text", "sort": "posted_at"}
    if countries:
        params["countries"] = to_codes(countries)
    if regions:
        params["regions"] = regions
    if work_mode:
        params["work_mode"] = work_mode
    if seniority:
        params["seniority"] = seniority
    if posted_within_days:
        params["posted_within_days"] = posted_within_days
    params.update(extra or {})
    jobs: list[Job] = []
    for q in queries:
        try:
            data = get_json(API, {**params, "q": q})
            ignored = (data.get("meta") or {}).get("ignored_params")
            if ignored:
                log.warning("freehire ignored parameters: %s", ignored)
            jobs += [parse(x) for x in data.get("data", [])]
        except Exception as e:
            log.warning("freehire '%s' failed: %s", q, e)
    return jobs
