"""Glues everything together: collect -> dedupe -> analyze -> filter -> rank."""

from __future__ import annotations

import logging
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable

from .classify import required_languages
from .filters import passes
from .models import Job
from .scoring import Profile, score_job
from .tailor import ats_report, job_keywords
from .sources import (ats, freehire, getonbrd, himalayas, jobgether, jobicy, jobspy_source, remoteok, remotive,
                      weworkremotely, workable_search)

log = logging.getLogger(__name__)


# name in config.yaml -> how to call it with its config block
SOURCES: dict[str, Callable[[dict], list[Job]]] = {
    "freehire": lambda c: freehire.fetch(c["queries"], c.get("limit", 50), c.get("countries"), c.get("regions"),
                                         c.get("work_mode"), c.get("seniority"), c.get("posted_within_days", 3),
                                         c.get("extra")),
    "getonbrd": lambda c: getonbrd.fetch(c["queries"], c.get("per_query", 50)),
    "workable": lambda c: workable_search.fetch(c["queries"], c.get("locations"), c.get("pages", 1)),
    "himalayas": lambda c: himalayas.fetch(c["queries"], c.get("country"), c.get("pages", 1)),
    "jobgether": lambda c: jobgether.fetch(c["queries"], c.get("locations"), c.get("pages", 1)),
    "jobicy": lambda c: jobicy.fetch(c["tags"], c.get("geo"), c.get("industry"), c.get("count", 50)),
    "remoteok": lambda c: remoteok.fetch(c["tags"]),
    "weworkremotely": lambda c: weworkremotely.fetch(c["categories"]),
    "remotive": lambda c: remotive.fetch(c["queries"], c.get("per_query", 50)),
    "company_boards": lambda c: ats.fetch(c["boards"], c.get("title_keywords")),
    "jobspy": lambda c: jobspy_source.fetch(c["searches"], c.get("defaults")),
}


TECH_BOARDS = {"getonbrd", "remoteok", "weworkremotely"}  # mostly tech / digital jobs


def _slug(term: str) -> str:
    return "-".join(str(term).lower().split())


def with_search_terms(name: str, c: dict, terms: list[str], fields: list[str] | None = None) -> dict:
    """Fills what a source block leaves out with your search terms (config `search_terms`, or the
    `target_roles` of your profile), so nobody gets programming jobs by default."""
    from .fields import WWR_CATEGORIES
    c = dict(c)
    if terms:
        if name in ("remoteok", "jobicy"):
            c.setdefault("tags", [_slug(t) for t in terms])
        elif name == "company_boards":
            c.setdefault("title_keywords", list(terms))
        elif name == "jobspy":
            if not c.get("searches"):
                c["searches"] = [{"site_name": ["indeed", "linkedin"], "search_term": t, **(c.get("search_defaults") or {})}
                                 for t in terms]
        elif name != "weworkremotely":
            c.setdefault("queries", list(terms))
    if name == "company_boards" and c.get("lists"):
        from .sources import ats
        c["boards"] = list(c.get("boards") or []) + ats.load_lists(c["lists"])
    if name == "weworkremotely" and not c.get("categories"):
        c["categories"] = sorted({cat for f in (fields or ["tech"]) for cat in WWR_CATEGORIES.get(f, [])})
    return c


def _tasks(cfg: dict) -> list[tuple[str, Callable[[], list[Job]]]]:
    """One task per source enabled in config.yaml (missing ones, or enabled: false, do not run)."""
    from .fields import uses_tech_boards
    terms = cfg.get("search_terms") or []
    fields = cfg.get("_fields") or []
    tasks = []
    for name, c in (cfg.get("sources") or {}).items():
        if c is None:
            c = {}
        if not c.get("enabled", True):
            continue
        if name not in SOURCES:
            log.warning("unknown source in config.yaml: %s (options: %s)", name, ", ".join(SOURCES))
            continue
        if name in TECH_BOARDS and fields and not uses_tech_boards(fields) and c.get("enabled") is not True:
            log.info("%s skipped: it lists mostly tech jobs (set enabled: true to keep it)", name)
            continue
        conf = with_search_terms(name, c, terms, fields)
        needed = {"jobicy": "tags", "remoteok": "tags", "weworkremotely": "categories",
                  "company_boards": "boards", "jobspy": "searches"}.get(name, "queries")
        if not conf.get(needed):
            log.warning("%s skipped: no %s (set search_terms in config.yaml or target_roles in your profile)", name, needed)
            continue
        tasks.append((name, (lambda fn=SOURCES[name], conf=conf: fn(conf))))
    return tasks


def collect(cfg: dict, workers: int = 8) -> list[Job]:
    """Queries every source in parallel: total time is the slowest source, not the sum."""
    jobs: list[Job] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(fn): name for name, fn in _tasks(cfg)}
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                got = fut.result()
                log.info("%s: %d jobs", name, len(got))
                jobs += got
            except Exception as e:  # one failing source never stops the rest
                log.warning("%s failed: %s", name, e)
    return jobs


def dedupe(jobs: list[Job]) -> list[Job]:
    """Drops duplicates by key and by (title, company): the same job is often on several boards."""
    out, keys, pairs = [], set(), set()
    for j in jobs:
        pair = (j.title.strip().lower(), j.company.strip().lower())
        if j.key in keys or (j.company and pair in pairs):
            continue
        keys.add(j.key)
        pairs.add(pair)
        out.append(j)
    return out


def analyze(jobs: list[Job], profile: Profile) -> list[Job]:
    for j in jobs:
        j.languages = required_languages(f"{j.title}\n{j.description}", j.lang)
        score_job(j, profile)
        j.keywords = job_keywords(j, profile, limit=15)
        if profile.cv_text:
            rep = ats_report(profile.cv_text, j, profile)
            j.ats_score, j.cv_add = rep.score, rep.add
    return jobs


def select(jobs: list[Job], cfg: dict, profile: Profile, seen=None) -> tuple[list[Job], Counter]:
    """Jobs for the digest: pass the filters, not sent before, best first, at most `max_per_digest`."""
    matching, rejected = matches(jobs, cfg, profile)
    fresh = []
    for j in matching:
        if seen is not None and (j.key in seen or (j.same_key and j.same_key in seen)):
            rejected["already-sent"] += 1
        else:
            fresh.append(j)
    return fresh[: cfg.get("max_per_digest", 15)], rejected


def matches(jobs: list[Job], cfg: dict, profile: Profile) -> tuple[list[Job], Counter]:
    """Every job that passes the filters, best first (also used by the dashboard)."""
    rejected: Counter = Counter()
    keep = []
    for j in jobs:
        ok, why = passes(j, cfg.get("filters", {}), profile.languages, fx_to_usd=cfg.get("fx_to_usd"))
        if ok:
            keep.append(j)
        else:
            rejected[why.split(" ")[0]] += 1
    from .priorities import apply
    apply(keep, cfg.get("priorities"))  # your preferences order the list; filters already removed what you reject
    return keep, rejected
