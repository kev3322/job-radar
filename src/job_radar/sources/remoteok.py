"""Remote OK (remoteok.com): public API. Its terms ask you to credit and link to Remote OK,
so every job keeps its remoteok.com link."""

from __future__ import annotations

from ..models import Job
from ..text import strip_html
from ._common import from_epoch, get_json, log

API = "https://remoteok.com/api"


def parse(x: dict) -> Job:
    return Job(
        source="remoteok",
        id=str(x.get("id")),
        title=x.get("position", ""),
        company=x.get("company", ""),
        url=x.get("url") or f"https://remoteok.com/remote-jobs/{x.get('slug', '')}",
        description=strip_html(x.get("description")) + " " + " ".join(x.get("tags") or []),
        location=x.get("location") or "Anywhere",
        countries=[x["location"]] if x.get("location") else [],
        modality="remote",
        salary_min=x.get("salary_min") or None,
        salary_max=x.get("salary_max") or None,
        salary_currency="USD" if (x.get("salary_min") or x.get("salary_max")) else None,
        salary_period="year",
        posted_at=from_epoch(x.get("epoch")),
        lang="en",
    )


def fetch(tags: list[str]) -> list[Job]:
    jobs: list[Job] = []
    for tag in tags:
        try:
            data = get_json(API, {"tag": tag})
            jobs += [parse(x) for x in data if isinstance(x, dict) and x.get("id")]  # data[0] is the legal notice
        except Exception as e:
            log.warning("remoteok '%s' failed: %s", tag, e)
    return jobs
