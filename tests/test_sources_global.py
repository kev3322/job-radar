"""Global sources (freehire, Workable, Jobgether, Jobicy) and CV, using the real shape of each API."""

from job_radar.scoring import Profile
from job_radar.sources import freehire, jobgether, jobicy, workable_search


def test_freehire_parse_and_country_codes(monkeypatch):
    seen = {}

    def fake(url, params=None, **k):
        seen.update(params)
        return {"meta": {}, "data": [{"public_slug": "backend-acme-x", "title": "Backend", "company": "Acme",
                                      "description": "Java y Spring", "countries": ["mx", "pe"], "work_mode": "remote",
                                      "skills": ["postman"], "posted_at": "2026-12-08T07:20:34Z",
                                      "enrichment": {"posting_language": "es"}}]}
    monkeypatch.setattr(freehire, "get_json", fake)
    (j,) = freehire.fetch(["backend"], countries=["Perú", "mx"], regions=["latam"])
    assert seen["countries"] == ["pe", "mx"] and seen["regions"] == ["latam"]
    assert j.modality == "remote" and j.url.endswith("backend-acme-x") and "postman" in j.description


def test_workable_search_parse():
    j = workable_search.parse({"id": "1", "title": "Technical Systems Engineer", "company": {"title": "Devsu"},
                               "url": "https://jobs.workable.com/view/x", "description": "<p>TypeScript</p>",
                               "requirementsSection": "<li>3 años</li>", "location": {"countryName": "Peru"},
                               "locations": ["TELECOMMUTE", "Peru"], "workplace": "remote",
                               "created": "2026-12-08T20:48:36.547Z", "language": "en"})
    assert (j.company, j.modality, j.countries) == ("Devsu", "remote", ["Peru"])


def test_jobgether_salary_parse():
    j = jobgether.parse({"id": "6b", "title": "Software Engineer I, Backend", "company": "Affirm",
                         "url": "https://jobgether.com/offer/6b", "location": "North America, Canada",
                         "remote": "Full Remote", "experience": "Junior (1-2 years)",
                         "salaryRange": "101000-151000 CAD", "jobFunctions": ["Software Engineer"],
                         "postedAt": "2026-12-08T03:32:12.096Z"})
    assert (j.salary_min, j.salary_currency, j.salary_period, j.modality) == (101000, "CAD", "year", "remote")


def test_jobicy_parse():
    j = jobicy.parse({"id": 1, "jobTitle": "QA Engineer", "companyName": "BTSE", "url": "https://jobicy.com/jobs/1",
                      "jobGeo": "Hong Kong,  Malaysia", "jobDescription": "<p>Cypress</p>",
                      "pubDate": "2026-12-08T18:57:59+00:00"})
    assert j.countries == ["Hong Kong", "Malaysia"] and j.description == "Cypress"


def test_profile_reads_skills_from_cv(tmp_path):
    (tmp_path / "cv.tex").write_text(r"\skill{Backend}{Python, Node.js, Express.js, MongoDB, Kubernetes}")
    p = Profile.from_dict({"skills": [{"name": "Python", "level": "strong"}], "cv_file": "cv.tex",
                           "english_level": "B2"}, base_dir=tmp_path)
    names = {s.name for s in p.skills}
    assert {"Python", "Node.js", "MongoDB", "Kubernetes"} <= names
    assert p.languages == {"en": "B2"}  # old format still works
