"""Configurable filters (the `filters` section of config.yaml).

Every filter is optional: what you leave out does not filter. That way the same tool works
for someone in Bogotá, Madrid or São Paulo.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .classify import languages_ok
from .geo import expand
from .models import Job
from .text import contains_term, normalize


def _aware(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _any_place(terms: list[str], places_norm: str) -> bool:
    # each term is expanded too: "mx" -> "mx mexico", "México" -> "mexico"
    return any(contains_term(places_norm, t) for term in terms for t in {normalize(term), *expand([term]).split(" | ")} if t)


def passes(job: Job, f: dict, my_languages: dict[str, str] | None = None,
           now: datetime | None = None, fx_to_usd: dict[str, float] | None = None) -> tuple[bool, str]:
    """Returns (passes, reason_if_not)."""
    now = now or datetime.now(timezone.utc)

    modalities = f.get("modalities")
    if modalities and job.modality not in modalities and not (
        job.modality == "unknown" and f.get("include_unknown_modality", True)
    ):
        return False, f"modality {job.modality}"

    places = expand([job.location, *job.countries])

    # On-site / hybrid: is it somewhere you can commute to?
    onsite_places = f.get("onsite_locations") or f.get("countries")
    if onsite_places and job.modality != "remote" and not _any_place(onsite_places, places):
        return False, f"location {job.location or '?'}"

    # Remote: does it accept people from where you are? (passes if the posting does not say)
    remote_ok = f.get("remote_allowed")
    if remote_ok and job.modality == "remote" and job.countries and not _any_place(remote_ok, places):
        return False, f"remote-restricted {job.location}"

    min_usd = f.get("min_salary_usd_month")
    if min_usd:
        lo, hi = job.monthly_salary_usd(fx_to_usd)
        best = hi or lo
        if best is None and not f.get("include_without_salary", True):
            return False, "no-salary"
        if best is not None and best < min_usd:
            return False, f"salary {best:.0f} USD/month"

    if f.get("respect_languages", f.get("respect_english_level", True)) and my_languages:
        ok, why = languages_ok(job.languages, my_languages)
        if not ok:
            return False, f"language {why}"

    max_age = f.get("max_age_hours")
    if max_age and job.posted_at and _aware(job.posted_at) < now - timedelta(hours=max_age):
        return False, "too-old"

    title = normalize(job.title)
    for word in f.get("exclude_title_words") or []:
        if contains_term(title, word):
            return False, f"title-excluded '{word}'"
    include = f.get("include_title_words")
    if include and not any(contains_term(title, w) for w in include):
        return False, "title-no-keyword"

    for word in f.get("exclude_companies") or []:
        if normalize(word) in normalize(job.company):
            return False, f"company {job.company}"

    if job.score < f.get("min_score", 0):
        return False, f"score {job.score}"

    return True, ""
