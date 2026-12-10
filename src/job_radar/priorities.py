"""Priorities: what you PREFER. They never hide a job (filters do that); they only order the list.

config.yaml:

    priorities:
      countries: [United States, Canada, LATAM]   # first = most wanted; regions: LATAM, Europe, Worldwide
      modalities: [remote, hybrid]
      languages: [es, en]                          # preferred working language
      usd: true                                    # salaries paid in US dollars go up

A job gets a priority from 0 to 100 (how high it sits in each of your lists) and the final order mixes
it with the match score: order = 60 % match + 40 % priority. A country you did not list still appears,
lower down.
"""

from __future__ import annotations

from .geo import expand, to_codes
from .models import Job
from .text import normalize

REGIONS = {
    "latam": ["latam", "latin america", "latinoamerica", "america latina", "south america", "sudamerica",
              "ar", "bo", "br", "cl", "co", "cr", "ec", "gt", "hn", "mx", "ni", "pa", "pe", "py", "sv", "uy", "ve"],
    "europe": ["europe", "europa", "emea", "eu", "es", "pt", "fr", "de", "it", "nl", "ie", "gb", "uk", "pl", "se"],
    "north america": ["north america", "norteamerica", "us", "ca", "usa"],
    "worldwide": ["worldwide", "anywhere", "global", "remote", "remoto"],
}
REGION_ALIASES = {"europa": "europe", "america latina": "latam", "latinoamerica": "latam", "america do norte": "north america",
                  "norteamerica": "north america", "america del norte": "north america", "todo el mundo": "worldwide",
                  "mundo": "worldwide", "mundial": "worldwide", "qualquer lugar": "worldwide", "cualquier lugar": "worldwide"}
WEIGHTS = {"countries": 0.5, "modalities": 0.25, "languages": 0.15, "usd": 0.10}
MATCH_SHARE = 0.6


def _rank_value(position: int | None, size: int) -> float:
    """1.0 for the first item of a list, a bit less for each next one, 0 when not listed."""
    if position is None or size == 0:
        return 0.0
    return 1.0 - position / (size + 1)


def _place_terms(entry: str) -> list[str]:
    key = normalize(entry)
    key = REGION_ALIASES.get(key, key)
    if key in REGIONS:
        return REGIONS[key]
    codes = to_codes([entry])
    return [key] + codes


def country_position(job: Job, countries: list[str]) -> int | None:
    text = expand(job.countries + [job.location]) + " " + normalize(job.company)
    words = set(text.replace("|", " ").replace(",", " ").split()) | set(to_codes(job.countries))
    for i, entry in enumerate(countries):
        for term in _place_terms(entry):
            term = term.strip().lower()
            if (len(term) <= 3 and term in words) or (len(term) > 3 and term in text):
                return i
    return None


def language_position(job: Job, languages: list[str]) -> int | None:
    spoken = [job.lang[:2].lower()] if job.lang else []
    spoken += list(job.languages)
    for i, code in enumerate(languages):
        if code[:2].lower() in spoken:
            return i
    return None


def priority(job: Job, prio: dict) -> int:
    """0-100: how well the job fits your preferences (not a filter)."""
    if not prio:
        return 0
    parts: dict[str, float] = {}
    if prio.get("countries"):
        c = prio["countries"]
        parts["countries"] = _rank_value(country_position(job, c), len(c))
    if prio.get("modalities"):
        m = [x.lower() for x in prio["modalities"]]
        parts["modalities"] = _rank_value(m.index(job.modality) if job.modality in m else None, len(m))
    if prio.get("languages"):
        lg = prio["languages"]
        parts["languages"] = _rank_value(language_position(job, lg), len(lg))
    if prio.get("usd"):
        parts["usd"] = 1.0 if (job.salary_currency or "").upper() == "USD" else 0.0
    if not parts:
        return 0
    total = sum(WEIGHTS[k] for k in parts)
    return round(100 * sum(WEIGHTS[k] * v for k, v in parts.items()) / total)


def order_key(job: Job) -> float:
    return MATCH_SHARE * job.score + (1 - MATCH_SHARE) * job.priority


def apply(jobs: list[Job], prio: dict | None) -> list[Job]:
    """Sets job.priority and sorts: best mix of match and preferences first."""
    for j in jobs:
        j.priority = priority(j, prio or {})
    if prio:
        jobs.sort(key=order_key, reverse=True)
    else:
        jobs.sort(key=lambda j: j.score, reverse=True)
    return jobs
