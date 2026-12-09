"""Global sources (freehire, Workable, Jobgether, Jobicy), channels and CV, using the real shape of each API."""

import json

from job_radar import cli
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


def test_cli_webhook_channel_posts_json(tmp_path, monkeypatch):
    from job_radar import pipeline
    from job_radar.models import Job
    from job_radar.notify import webhooks

    monkeypatch.setattr(pipeline, "collect", lambda cfg: [
        Job(source="t", id="1", title="Backend Developer", company="Acme", url="https://x", description="Python")])
    sent = []
    monkeypatch.setattr(webhooks, "send_json", lambda payload, url=None: sent.append(payload))
    monkeypatch.setenv("WEBHOOK_URL", "https://example.invalid/hook")
    (tmp_path / "c.yaml").write_text("channels: [webhook]\nui_language: en\n")
    (tmp_path / "p.yaml").write_text("target_roles: [backend]\nskills: [{name: Python, level: strong}]\n")
    rc = cli.main(["--config", str(tmp_path / "c.yaml"), "--profile", str(tmp_path / "p.yaml"),
                   "--state", str(tmp_path / "seen.json")])
    assert rc == 0 and sent[0]["count"] == 1 and sent[0]["jobs"][0]["score"] == 100
    assert "jobs for you" in sent[0]["header"]
    assert "t:1" in json.loads((tmp_path / "seen.json").read_text())


def test_dashboard_keeps_history_and_first_seen(tmp_path):
    from job_radar import dashboard
    from job_radar.models import Job

    path = tmp_path / "jobs.json"
    a = Job(source="t", id="a", title="A", company="X", url="u", score=50)
    b = Job(source="t", id="b", title="B", company="Y", url="u", score=90)
    dashboard.update(path, [a])
    first = json.loads(path.read_text())["jobs"][0]["first_seen"]
    dashboard.update(path, [a, b])
    data = json.loads(path.read_text())["jobs"]
    assert [j["key"] for j in data] == ["t:b", "t:a"]          # best score first
    assert data[1]["first_seen"] == first                      # history kept


def test_cli_skips_channels_without_secrets(tmp_path, monkeypatch):
    from job_radar import pipeline
    from job_radar.models import Job

    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setattr(pipeline, "collect", lambda cfg: [
        Job(source="t", id="1", title="Backend Developer", company="Acme", url="https://x", description="Python")])
    (tmp_path / "c.yaml").write_text(f"channels: [telegram]\ndashboard_file: {tmp_path / 'jobs.json'}\n")
    (tmp_path / "p.yaml").write_text("target_roles: [backend]\nskills: [Python]\n")
    rc = cli.main(["--config", str(tmp_path / "c.yaml"), "--profile", str(tmp_path / "p.yaml"),
                   "--state", str(tmp_path / "seen.json")])
    assert rc == 0                                  # no failure, just a warning
    assert not (tmp_path / "seen.json").exists()    # nothing marked as sent
    assert (tmp_path / "jobs.json").exists()        # dashboard still updated
