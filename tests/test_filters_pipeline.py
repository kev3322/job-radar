from datetime import datetime, timedelta, timezone

from job_radar.digest import build_html_messages
from job_radar.filters import passes
from job_radar.models import Job
from job_radar.pipeline import dedupe
from job_radar.sources.getonbrd import parse as parse_gob
from job_radar.sources.jobspy_source import row_to_job
from job_radar.store import SeenStore

NOW = datetime(2026, 12, 9, tzinfo=timezone.utc)


def mk(**kw):
    base = dict(source="t", id="1", title="Backend Jr", company="Acme", url="https://x", score=80,
                modality="remote", posted_at=NOW)
    base.update(kw)
    return Job(**base)


def test_salary_filter_only_when_usd():
    f = {"min_salary_usd_month": 1000}
    assert not passes(mk(salary_min=500, salary_max=700, salary_currency="USD", salary_period="month"), f, {"en": "B2"}, NOW)[0]
    assert passes(mk(salary_min=500, salary_currency="PEN", salary_period="month"), f, {"en": "B2"}, NOW)[0]
    assert passes(mk(salary_max=24000, salary_currency="USD", salary_period="year"), f, {"en": "B2"}, NOW)[0]


def test_country_filter_skips_remote():
    f = {"onsite_locations": ["Perú"]}
    assert passes(mk(modality="remote", location="Chile"), f, {"en": "B2"}, NOW)[0]
    assert not passes(mk(modality="onsite", location="Santiago, Chile"), f, {"en": "B2"}, NOW)[0]
    assert passes(mk(modality="hybrid", location="Lima, Perú"), f, {"en": "B2"}, NOW)[0]


def test_english_age_title_score():
    assert not passes(mk(languages={"en": "C1"}), {}, {"en": "B2"}, NOW)[0]
    assert passes(mk(languages={"en": "C1"}), {}, {}, NOW)[0]  # profile without languages: no filtering
    assert not passes(mk(posted_at=NOW - timedelta(days=5)), {"max_age_hours": 72}, {"en": "B2"}, NOW)[0]
    assert not passes(mk(title="Senior Backend"), {"exclude_title_words": ["senior"]}, {"en": "B2"}, NOW)[0]
    assert not passes(mk(score=10), {"min_score": 35}, {"en": "B2"}, NOW)[0]


def test_salary_converted_with_fx():
    f = {"min_salary_usd_month": 1000}
    job = mk(salary_min=2500, salary_max=3000, salary_currency="PEN", salary_period="month")
    assert not passes(job, f, {}, NOW, fx_to_usd={"PEN": 0.27})[0]  # ~810 USD
    assert passes(job, f, {}, NOW, fx_to_usd={"PEN": 0.40})[0]


def test_iso_codes_match_country_names():
    f = {"remote_allowed": ["Perú"], "onsite_locations": ["España"]}
    assert passes(mk(modality="remote", countries=["mx", "pe"]), f, {}, NOW)[0]
    assert not passes(mk(modality="remote", countries=["us"], location="US"), f, {}, NOW)[0]
    assert passes(mk(modality="hybrid", countries=["es"], location="Madrid"), f, {}, NOW)[0]


def test_dedupe_same_offer_two_portals():
    a = mk(source="linkedin", id="1")
    b = mk(source="indeed", id="9")
    assert len(dedupe([a, b])) == 1


def test_parse_getonbrd():
    item = {"id": "dev-acme", "links": {"public_url": "https://www.getonbrd.com/jobs/dev-acme"},
            "attributes": {"title": "Dev", "description": "<ul><li>Python</li></ul>", "remote": True,
                           "remote_modality": "fully_remote", "countries": ["Remoto"], "lang": "es",
                           "min_salary": 1500, "max_salary": 2000, "published_at": 1796645970,
                           "company": {"data": {"attributes": {"name": "Acme"}}}}}
    j = parse_gob(item)
    assert (j.company, j.modality, j.salary_currency, j.description) == ("Acme", "remote", "USD", "Python")


def test_row_to_job_handles_nan():
    j = row_to_job({"site": "indeed", "id": "in-1", "title": "QA", "company": "X", "job_url": "u",
                    "location": "Lima, Lima, PE", "min_amount": float("nan"), "description": "Trabajo híbrido",
                    "is_remote": False, "date_posted": "2026-12-08"})
    assert j.salary_min is None and j.modality == "hybrid" and j.posted_at.year == 2026


def test_digest_splits_long_messages():
    jobs = [mk(id=str(i), title=f"Oferta {i}" + "x" * 300, company=f"C{i}") for i in range(30)]
    msgs = build_html_messages(jobs, "hdr")
    assert len(msgs) > 1 and all(len(m) <= 4096 for m in msgs)


def test_seen_store_roundtrip(tmp_path):
    s = SeenStore(tmp_path / "seen.json")
    s.add("a:1")
    s.save()
    assert "a:1" in SeenStore(tmp_path / "seen.json")
