"""Jobicy (jobicy.com): remote jobs, public API, no key.
Terms: credit Jobicy and keep its link; do not poll more than once per hour.
"""

from __future__ import annotations

from datetime import datetime

from ..models import Job
from ..text import strip_html
from ._common import get_json, log

API = "https://jobicy.com/api/v2/remote-jobs"
PERIOD = {"yearly": "year", "annual": "year", "monthly": "month", "hourly": "hour"}


def parse(x: dict) -> Job:
    geo = x.get("jobGeo") or "Anywhere"
    posted = x.get("pubDate")
    try:
        posted_at = datetime.fromisoformat(posted) if posted else None
    except ValueError:
        posted_at = None
    return Job(
        source="jobicy",
        id=str(x.get("id")),
        title=x.get("jobTitle", ""),
        company=x.get("companyName", ""),
        url=x.get("url", ""),
        description=strip_html(x.get("jobDescription") or x.get("jobExcerpt")),
        location=geo,
        countries=[g.strip() for g in geo.split(",") if g.strip()],
        modality="remote",
        salary_min=x.get("salaryMin") or x.get("annualSalaryMin"),
        salary_max=x.get("salaryMax") or x.get("annualSalaryMax"),
        salary_currency=x.get("salaryCurrency"),
        salary_period=PERIOD.get((x.get("salaryPeriod") or "yearly").lower()),
        posted_at=posted_at,
        lang="en",
    )


def fetch(tags: list[str], geo: str | None = None, industry: str | None = None, count: int = 50) -> list[Job]:
    jobs: list[Job] = []
    for tag in tags:
        params = {"tag": tag, "count": count}
        if geo:
            params["geo"] = geo
        if industry:
            params["industry"] = industry
        try:
            jobs += [parse(x) for x in get_json(API, params).get("jobs", [])]
        except Exception as e:
            log.warning("jobicy '%s' failed: %s", tag, e)
    return jobs
