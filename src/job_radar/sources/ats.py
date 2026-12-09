"""Career pages of specific companies on the most common ATSs, through their public APIs:

* Greenhouse: jobs.5ca.com, Canonical...       -> board = "5ca", "canonical"
* Lever:      jobs.lever.co/ciandt             -> company = "ciandt"
* Workable:   apply.workable.com/supportyourapp -> account = "supportyourapp"
* Ashby:      jobs.ashbyhq.com/openai          -> board = "openai"

Ready-made lists of companies live in company_lists/ (e.g. `lists: [career-ops]`, ~90 companies
taken from career-ops by @santifer).

These APIs return every opening of the company, so jobs are filtered by words in the
title (`title_keywords`).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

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


# --------------------------------------------------------------------- Ashby
ASHBY_PERIOD = {"1 YEAR": "year", "1 MONTH": "month", "1 WEEK": "week", "1 DAY": "day", "1 HOUR": "hour"}


def parse_ashby(x: dict, board: str, company: str = "") -> Job:
    places = [x.get("location") or ""] + [s.get("location", "") for s in x.get("secondaryLocations") or []]
    places = [p for p in places if p]
    country = ((x.get("address") or {}).get("postalAddress") or {}).get("addressCountry")
    wt = (x.get("workplaceType") or "").lower()
    modality = {"remote": "remote", "hybrid": "hybrid", "onsite": "onsite", "on-site": "onsite"}.get(wt)
    if not modality and x.get("isRemote"):
        modality = "remote"
    desc = x.get("descriptionPlain") or html_text(x.get("descriptionHtml"))
    salary = next((c for c in (x.get("compensation") or {}).get("summaryComponents") or []
                   if c.get("compensationType") == "Salary" and (c.get("minValue") or c.get("maxValue"))), None)
    return Job(
        source=f"ashby:{board}",
        id=str(x.get("id", "")),
        title=x.get("title", ""),
        company=company or board,
        url=x.get("jobUrl") or x.get("applyUrl", ""),
        description=desc,
        location=", ".join(places),
        countries=sorted({p for p in [*places, country] if p}),
        modality=modality or modality_from_text(f"{', '.join(places)} {desc[:1500]}"),
        salary_min=salary.get("minValue") if salary else None,
        salary_max=salary.get("maxValue") if salary else None,
        salary_currency=salary.get("currencyCode") if salary else None,
        salary_period=ASHBY_PERIOD.get(salary.get("interval", "")) if salary else None,
        posted_at=_iso(x.get("publishedAt")),
    )


def ashby(board: str, keywords: list[str] | None, company: str = "") -> list[Job]:
    data = get_json(f"https://api.ashbyhq.com/posting-api/job-board/{board}", {"includeCompensation": "true"})
    return [parse_ashby(x, board, company) for x in data.get("jobs", [])
            if x.get("isListed", True) and matches_any(x.get("title", ""), keywords)]


# ----------------------------------------------------------------------- all
PROVIDERS = {"greenhouse": greenhouse, "lever": lever, "workable": workable, "ashby": ashby}
LISTS_DIR = Path(__file__).resolve().parent.parent / "company_lists"


def load_lists(names: list[str]) -> list[dict]:
    """Ready-made company lists from company_lists/<name>.yaml (e.g. "career-ops")."""
    boards = []
    for name in names or []:
        path = LISTS_DIR / f"{name}.yaml"
        if not path.exists():
            log.warning("unknown company list: %s (options: %s)", name, ", ".join(p.stem for p in LISTS_DIR.glob("*.yaml")))
            continue
        boards += yaml.safe_load(path.read_text(encoding="utf-8")) or []
    return boards


def _one(b: dict, default_keywords: list[str] | None) -> list[Job]:
    fn = PROVIDERS.get(b.get("provider", ""))
    if not fn:
        log.warning("unknown ATS: %s", b)
        return []
    try:
        kw = b.get("title_keywords", default_keywords)
        jobs = fn(b["name"], kw, b["company"]) if fn is ashby and b.get("company") else fn(b["name"], kw)
        for j in jobs:
            if b.get("company"):
                j.company = b["company"]
        return jobs
    except Exception as e:
        log.warning("%s/%s failed: %s", b.get("provider"), b.get("name"), e)
        return []


def fetch(boards: list[dict], default_keywords: list[str] | None = None, workers: int = 8) -> list[Job]:
    """`boards`: [{provider: greenhouse, name: canonical, title_keywords: [...]}, ...], read in parallel."""
    seen, unique = set(), []
    for b in boards:
        k = (b.get("provider"), str(b.get("name", "")).lower())
        if k not in seen:
            seen.add(k)
            unique.append(b)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return [j for jobs in pool.map(lambda b: _one(b, default_keywords), unique) for j in jobs]
