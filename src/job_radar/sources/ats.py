"""Career pages of specific companies on the most common ATSs, through their public APIs:

* Greenhouse: jobs.5ca.com, Canonical...       -> board = "5ca", "canonical"
* Lever:      jobs.lever.co/ciandt             -> company = "ciandt"
* Workable:   apply.workable.com/supportyourapp -> account = "supportyourapp"

These APIs return every opening of the company, so jobs are filtered by words in the
title (`title_keywords`).
"""

from __future__ import annotations

from ..classify import modality_from_text
from ..models import Job
from ._common import from_epoch, get_json, html_text, log, matches_any


# ---------------------------------------------------------------- Greenhouse
def parse_greenhouse(x: dict, board: str) -> Job:
    loc = (x.get("location") or {}).get("name", "")
    desc = html_text(x.get("content"))
    return Job(
        source=f"greenhouse:{board}",
        id=str(x.get("id")),
        title=x.get("title", ""),
        company=x.get("company_name") or board,
        url=x.get("absolute_url", ""),
        description=desc,
        location=loc,
        countries=[p.strip() for p in loc.replace(";", ",").split(",") if p.strip()],
        modality=modality_from_text(f"{loc} {x.get('title', '')} {desc[:1500]}"),
        posted_at=_iso(x.get("first_published") or x.get("updated_at")),
    )


def _iso(s):
    from datetime import datetime
    try:
        return datetime.fromisoformat(s) if s else None
    except ValueError:
        return None


def greenhouse(board: str, keywords: list[str] | None) -> list[Job]:
    data = get_json(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs", {"content": "true"})
    return [parse_greenhouse(x, board) for x in data.get("jobs", []) if matches_any(x.get("title", ""), keywords)]


# --------------------------------------------------------------------- Lever
def parse_lever(x: dict, company: str) -> Job:
    cat = x.get("categories") or {}
    places = cat.get("allLocations") or ([cat["location"]] if cat.get("location") else [])
    lists = " ".join(f"{li.get('text', '')}: {html_text(li.get('content'))}" for li in x.get("lists") or [])
    desc = f"{x.get('descriptionPlain', '')} {lists} {x.get('additionalPlain', '')}".strip()
    wt = (x.get("workplaceType") or "").lower()
    modality = {"remote": "remote", "hybrid": "hybrid", "onsite": "onsite", "on-site": "onsite"}.get(wt)
    return Job(
        source=f"lever:{company}",
        id=x.get("id", ""),
        title=x.get("text", ""),
        company=company,
        url=x.get("hostedUrl", ""),
        description=desc,
        location=", ".join(places),
        countries=places,
        modality=modality or modality_from_text(f"{', '.join(places)} {desc[:1500]}"),
        posted_at=from_epoch(x.get("createdAt")),
    )


def lever(company: str, keywords: list[str] | None) -> list[Job]:
    data = get_json(f"https://api.lever.co/v0/postings/{company}", {"mode": "json"})
    return [parse_lever(x, company) for x in data if matches_any(x.get("text", ""), keywords)]


# ------------------------------------------------------------------ Workable
def parse_workable(x: dict, account: str, company_name: str) -> Job:
    locs = x.get("locations") or []
    places = sorted({l.get("country", "") for l in locs if l.get("country")}) or [x.get("country", "")]
    city = x.get("city") or ""
    desc = html_text(x.get("description"))
    return Job(
        source=f"workable:{account}",
        id=x.get("shortcode", ""),
        title=x.get("title", ""),
        company=company_name or account,
        url=x.get("url") or x.get("shortlink", ""),
        description=desc,
        location=", ".join(p for p in [city, *places] if p),
        countries=[p for p in places if p],
        modality="remote" if x.get("telecommuting") else modality_from_text(desc[:1500]),
        posted_at=_iso(x.get("published_on") or x.get("created_at")),
    )


def workable(account: str, keywords: list[str] | None) -> list[Job]:
    data = get_json(f"https://apply.workable.com/api/v1/widget/accounts/{account}", {"details": "true"})
    return [parse_workable(x, account, data.get("name", "")) for x in data.get("jobs", [])
            if matches_any(x.get("title", ""), keywords)]


# ----------------------------------------------------------------------- all
PROVIDERS = {"greenhouse": greenhouse, "lever": lever, "workable": workable}


def fetch(boards: list[dict], default_keywords: list[str] | None = None) -> list[Job]:
    """`boards`: [{provider: greenhouse, name: canonical, title_keywords: [...]}, ...]"""
    jobs: list[Job] = []
    for b in boards:
        fn = PROVIDERS.get(b.get("provider", ""))
        if not fn:
            log.warning("unknown ATS: %s", b)
            continue
        try:
            jobs += fn(b["name"], b.get("title_keywords", default_keywords))
        except Exception as e:
            log.warning("%s/%s failed: %s", b.get("provider"), b.get("name"), e)
    return jobs
