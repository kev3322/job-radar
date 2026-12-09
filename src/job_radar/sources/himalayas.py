"""Himalayas (himalayas.app): remote jobs, public search API with a candidate-country filter."""

from __future__ import annotations

from ..models import Job
from ..text import strip_html
from ._common import from_epoch, get_json, log, summarize_places

API = "https://himalayas.app/jobs/api/search"
PERIOD = {"annual": "year", "yearly": "year", "monthly": "month", "hourly": "hour", "weekly": "week"}


def parse(x: dict) -> Job:
    places = x.get("locationRestrictions") or []
    return Job(
        source="himalayas",
        id=x.get("guid") or x.get("applicationLink"),
        title=x.get("title", ""),
        company=x.get("companyName", ""),
        url=x.get("applicationLink") or x.get("guid", ""),
        description=strip_html(x.get("description") or x.get("excerpt")),
        location=summarize_places(places) or "Anywhere",
        countries=places,
        modality="remote",
        salary_min=x.get("minSalary"),
        salary_max=x.get("maxSalary"),
        salary_currency=x.get("currency"),
        salary_period=PERIOD.get((x.get("salaryPeriod") or "").lower()),
        posted_at=from_epoch(x.get("pubDate")),
    )


def fetch(queries: list[str], country: str | None = None, pages: int = 1) -> list[Job]:
    jobs: list[Job] = []
    for q in queries:
        for page in range(1, pages + 1):
            params = {"q": q, "page": page}
            if country:
                params["country"] = country
            try:
                jobs += [parse(x) for x in get_json(API, params).get("jobs", [])]
            except Exception as e:
                log.warning("himalayas '%s' failed: %s", q, e)
                break
    return jobs
