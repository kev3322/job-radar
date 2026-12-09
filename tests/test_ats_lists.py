"""Ashby boards and the career-ops company list."""

from job_radar import init, pipeline
from job_radar.sources import ats

# Real shape of api.ashbyhq.com/posting-api/job-board/<board>?includeCompensation=true (2026-12)
ASHBY = {"apiVersion": "1", "jobs": [
    {"id": "d4fa8961", "title": "QA Automation Engineer", "department": "Eng", "team": "Eng", "employmentType": "FullTime",
     "location": "Remote - LATAM", "secondaryLocations": [{"location": "Colombia"}], "publishedAt": "2026-12-08T19:39:25.587+00:00",
     "isListed": True, "isRemote": True, "workplaceType": "Remote",
     "address": {"postalAddress": {"addressCountry": "Mexico", "addressLocality": "CDMX"}},
     "jobUrl": "https://jobs.ashbyhq.com/acme/d4fa8961", "applyUrl": "https://jobs.ashbyhq.com/acme/d4fa8961/application",
     "descriptionHtml": "<p>Postman and Cypress</p>", "descriptionPlain": "Postman and Cypress",
     "compensation": {"summaryComponents": [
         {"compensationType": "Salary", "interval": "1 YEAR", "currencyCode": "USD", "minValue": 30000, "maxValue": 42000},
         {"compensationType": "EquityCashValue", "interval": "1 YEAR", "currencyCode": "USD", "minValue": None, "maxValue": None}]}},
    {"id": "x2", "title": "Account Executive", "isListed": True, "location": "London", "jobUrl": "u"},
    {"id": "x3", "title": "QA Lead (hidden)", "isListed": False, "location": "London", "jobUrl": "u"},
]}


def test_parse_ashby(monkeypatch):
    monkeypatch.setattr(ats, "get_json", lambda url, params=None: ASHBY)
    (j,) = ats.ashby("acme", ["qa"], "Acme Inc")
    assert (j.source, j.company, j.modality) == ("ashby:acme", "Acme Inc", "remote")
    assert j.url == "https://jobs.ashbyhq.com/acme/d4fa8961"
    assert set(j.countries) == {"Remote - LATAM", "Colombia", "Mexico"}
    assert (j.salary_min, j.salary_max, j.salary_currency, j.salary_period) == (30000, 42000, "USD", "year")
    assert j.posted_at.year == 2026 and "Cypress" in j.description


def test_career_ops_list_loads_and_is_credited():
    boards = ats.load_lists(["career-ops"])
    assert len(boards) >= 80
    assert {b["provider"] for b in boards} <= set(ats.PROVIDERS)
    assert all(b["name"] and b["company"] for b in boards)
    text = (ats.LISTS_DIR / "career-ops.yaml").read_text(encoding="utf-8")
    assert "santifer" in text and "MIT" in text
    assert ats.load_lists(["nope"]) == []


def test_lists_merge_into_company_boards():
    c = pipeline.with_search_terms("company_boards", {"lists": ["career-ops"], "boards": [{"provider": "lever", "name": "x"}]}, ["qa"])
    assert c["boards"][0]["name"] == "x" and len(c["boards"]) > 80 and c["title_keywords"] == ["qa"]


def test_fetch_dedupes_and_survives_errors(monkeypatch):
    calls = []

    def fake(name, kw, *a):
        calls.append(name)
        if name == "bad":
            raise RuntimeError("down")
        return []
    monkeypatch.setitem(ats.PROVIDERS, "greenhouse", fake)
    ats.fetch([{"provider": "greenhouse", "name": "a"}, {"provider": "greenhouse", "name": "A"},
               {"provider": "greenhouse", "name": "bad"}])
    assert sorted(calls) == ["a", "bad"]


def test_init_uses_list_only_for_tech():
    base = {"lang": "es", "roles": ["x"], "languages": {}, "country": "Mexico", "mode": "1"}
    assert init.build({**base, "fields": ["tech"]})[1]["sources"]["company_boards"] == {"lists": ["career-ops"]}
    assert init.build({**base, "fields": ["health"]})[1]["sources"]["company_boards"] == {"enabled": False}
