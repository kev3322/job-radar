"""Source parsers, using the real shape of each API (trimmed data)."""

import time

import pytest
from datetime import datetime, timezone

from job_radar import pipeline
from job_radar.filters import passes
from job_radar.models import Job
from job_radar.sources import ats, himalayas, remoteok, weworkremotely

NOW = datetime(2026, 12, 9, tzinfo=timezone.utc)
REMOTE_OK = ["Peru", "LATAM", "Worldwide", "Anywhere", "Anywhere in the World"]


def test_himalayas():
    j = himalayas.parse({"title": "Backend Specialist", "companyName": "Acme", "guid": "https://himalayas.app/x",
                         "applicationLink": "https://himalayas.app/x", "description": "<p>Python</p>",
                         "locationRestrictions": ["Argentina", "Chile", "Peru", "Mexico", "Uruguay"],
                         "minSalary": 30000, "maxSalary": 40000, "currency": "USD", "salaryPeriod": "annual",
                         "pubDate": 1796774676})
    assert j.modality == "remote" and j.salary_period == "year" and "and 1 more" in j.location
    assert j.monthly_salary_usd() == pytest.approx((2500, 40000 / 12))
    assert passes(j, {"remote_allowed": REMOTE_OK}, "B2", NOW)[0]


def test_remoteok_skips_legal_notice_and_restricts_region(monkeypatch):
    data = [{"legal": "..."}, {"id": "1", "position": "QA Engineer", "company": "X", "epoch": 1796572820,
                               "location": "USA", "tags": ["qa"], "url": "https://remoteok.com/remote-jobs/1",
                               "salary_min": 60000, "salary_max": 0}]
    monkeypatch.setattr(remoteok, "get_json", lambda *a, **k: data)
    jobs = remoteok.fetch(["qa"])
    assert len(jobs) == 1 and jobs[0].salary_max is None
    assert not passes(jobs[0], {"remote_allowed": REMOTE_OK}, {"en": "C2"}, NOW)[0]  # USA only


def test_weworkremotely_rss():
    xml = """<rss><channel><item><title>Upgrade: Backend Engineer</title><region>Anywhere in the World</region>
    <description>&lt;p&gt;Python &amp;amp; SQL&lt;/p&gt;</description><pubDate>Mon, 07 Dec 2026 10:00:00 +0000</pubDate>
    <guid>https://weworkremotely.com/remote-jobs/1</guid><link>https://weworkremotely.com/remote-jobs/1</link></item></channel></rss>"""
    (j,) = weworkremotely.parse_feed(xml)
    assert (j.company, j.title, j.description) == ("Upgrade", "Backend Engineer", "Python & SQL")
    assert passes(j, {"remote_allowed": REMOTE_OK}, "B2", NOW)[0]


def test_greenhouse_double_escaped_html():
    j = ats.parse_greenhouse({"id": 1, "title": "Associate Linux Support Engineer", "company_name": "Canonical",
                              "absolute_url": "https://x", "location": {"name": "Home based - Americas"},
                              "content": "&lt;p&gt;Linux &amp;amp; Bash&lt;/p&gt;",
                              "first_published": "2026-12-01T10:00:00-05:00"}, "canonical")
    assert j.description == "Linux & Bash" and j.modality == "remote"


def test_lever_workplace_type():
    j = ats.parse_lever({"id": "a", "text": "QA Analyst", "hostedUrl": "https://x", "workplaceType": "hybrid",
                         "categories": {"allLocations": ["Lima, Peru"]}, "descriptionPlain": "Cypress",
                         "lists": [{"text": "Requisitos", "content": "<li>Postman</li>"}], "createdAt": 1782224973062},
                        "ciandt")
    assert j.modality == "hybrid" and "Postman" in j.description and j.posted_at.year == 2026


def test_workable_and_title_keywords(monkeypatch):
    data = {"name": "SupportYourApp", "jobs": [
        {"title": "Technical Support Engineer", "shortcode": "A", "url": "https://x", "telecommuting": True,
         "locations": [{"country": "Peru"}], "published_on": "2026-12-07", "description": "<p>Linux</p>"},
        {"title": "Sales Manager", "shortcode": "B", "url": "https://y", "telecommuting": True, "locations": []}]}
    monkeypatch.setattr(ats, "get_json", lambda *a, **k: data)
    jobs = ats.fetch([{"provider": "workable", "name": "supportyourapp"}], ["support"])
    assert [j.title for j in jobs] == ["Technical Support Engineer"]
    assert jobs[0].modality == "remote" and jobs[0].company == "SupportYourApp"


def test_collect_runs_sources_in_parallel(monkeypatch):
    def slow(*a, **k):
        time.sleep(0.5)
        return [Job(source="s", id=str(time.time()), title="t", company="c", url="u")]
    for mod in (himalayas, remoteok, weworkremotely):
        monkeypatch.setattr(mod, "fetch", slow)
    cfg = {"sources": {"himalayas": {"queries": ["x"]}, "remoteok": {"tags": ["x"]},
                       "weworkremotely": {"categories": ["x"]}}}
    t0 = time.time()
    jobs = pipeline.collect(cfg)
    assert len(jobs) == 3 and time.time() - t0 < 1.2  # 3 x 0.5 s in series would be 1.5 s
