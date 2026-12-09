"""LinkedIn, Indeed, Glassdoor, Google Jobs... through the JobSpy library.

Use responsibly: JobSpy reads public pages without logging in. Keep `results_wanted` low and
the schedule reasonable (every few hours), or the sites will rate-limit you.
"""

from __future__ import annotations

import logging
import math
from datetime import datetime

from ..classify import modality_from_text
from ..models import Job

log = logging.getLogger(__name__)


def _clean(v):
    if v is None:
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    return v


def row_to_job(row: dict) -> Job:
    desc = _clean(row.get("description")) or ""
    location = _clean(row.get("location")) or ""
    posted = _clean(row.get("date_posted"))
    if posted is not None and not isinstance(posted, datetime):
        try:
            posted = datetime.fromisoformat(str(posted))
        except ValueError:
            posted = None
    interval = _clean(row.get("interval"))
    return Job(
        source=str(_clean(row.get("site")) or "jobspy"),
        id=str(_clean(row.get("id")) or row.get("job_url")),
        title=_clean(row.get("title")) or "",
        company=_clean(row.get("company")) or "",
        url=_clean(row.get("job_url")) or "",
        description=desc,
        location=location,
        countries=[location.split(",")[-1].strip()] if location else [],
        modality=modality_from_text(
            f"{row.get('title', '')} {location} {_clean(row.get('work_from_home_type')) or ''} {desc[:1500]}",
            is_remote=bool(_clean(row.get("is_remote"))),
        ),
        salary_min=_clean(row.get("min_amount")),
        salary_max=_clean(row.get("max_amount")),
        salary_currency=_clean(row.get("currency")),
        salary_period={"yearly": "year", "monthly": "month", "weekly": "week", "daily": "day", "hourly": "hour"}.get(
            str(interval).lower() if interval else "", None
        ),
        posted_at=posted,
    )


def fetch(searches: list[dict], defaults: dict | None = None) -> list[Job]:
    """`searches`: list of dicts with `jobspy.scrape_jobs` arguments (search_term, location...)."""
    try:
        from jobspy import scrape_jobs
    except ImportError:
        log.warning("python-jobspy is not installed; skipping this source")
        return []
    base = {"results_wanted": 20, "hours_old": 48, "description_format": "markdown", "verbose": 0}
    base.update(defaults or {})
    jobs: list[Job] = []
    for search in searches:
        args = {**base, **search}
        try:
            df = scrape_jobs(**args)
            jobs += [row_to_job(r) for r in df.to_dict(orient="records")]
        except Exception as e:
            log.warning("jobspy %s failed: %s", search.get("search_term"), e)
    return jobs
