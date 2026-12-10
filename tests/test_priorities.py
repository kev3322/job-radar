"""Priorities order jobs, they never hide them."""

from job_radar.models import Job
from job_radar.priorities import apply, priority

PRIO = {"countries": ["United States", "Canada", "LATAM"], "modalities": ["remote", "hybrid"],
        "languages": ["es", "en"], "usd": True}


def mk(i, countries, modality="remote", score=60, currency=None, langs=None, location=""):
    return Job(source="t", id=str(i), title="QA", company="c", url="u", countries=countries, modality=modality,
               score=score, salary_currency=currency, languages=langs or {}, location=location)


def test_country_order_and_unlisted_still_present():
    us, ca, co, de = mk(1, ["United States"]), mk(2, ["Canada"]), mk(3, ["co"]), mk(4, ["Germany"])
    out = apply([de, co, ca, us], PRIO)
    assert [j.id for j in out] == ["1", "2", "3", "4"]  # Germany not listed: still there, last
    assert out[0].priority > out[1].priority > out[2].priority > out[3].priority


def test_match_still_matters():
    weak_us = mk(1, ["United States"], score=20)
    strong_cl = mk(2, ["Chile"], score=95, location="Remote - Latin America")
    out = apply([weak_us, strong_cl], PRIO)
    assert out[0].id == "2"


def test_usd_modality_language():
    a = mk(1, ["Mexico"], modality="hybrid")
    b = mk(2, ["Mexico"], currency="USD", langs={"es": "native"})
    assert priority(b, PRIO) > priority(a, PRIO)


def test_no_priorities_orders_by_score():
    out = apply([mk(1, [], score=10), mk(2, [], score=90)], None)
    assert [j.id for j in out] == ["2", "1"] and out[0].priority == 0
