import json

from job_radar import cli
from job_radar.models import Job
from job_radar.scoring import Profile
from job_radar.tailor import ats_report, career_ops_pipeline_lines, job_keywords, tailor_markdown

PROFILE = Profile.from_dict({"skills": [{"name": "Python", "level": "strong"}, {"name": "Postman"},
                                        {"name": "SQL"}], "target_roles": ["qa"]})
JOB = Job("x", "1", "QA Automation Engineer (Python)", "Acme", "https://example.com/1",
          "We need Python and Postman for API testing. Python test automation, Cypress a plus. "
          "Strong SQL. Python again.")
CV = """# Kevin
## Experience
- Organised team meetings every week
- Built SQL reports for finance
- Wrote Python scripts that cut manual checks by 30%
## Skills
- Python, SQL
"""


def test_keywords_ranked_title_first():
    kw = job_keywords(JOB, PROFILE)
    assert kw[0] == "Python"
    assert {"Postman", "SQL", "Cypress", "API testing", "Test automation"} <= set(kw)


def test_report_splits_in_cv_add_and_gaps():
    rep = ats_report(CV, JOB, PROFILE)
    assert "Python" in rep.in_cv and "SQL" in rep.in_cv
    assert rep.add == ["Postman"]               # you have it, the CV does not say so
    assert "Cypress" in rep.gaps                # never claimed
    assert 0 < rep.score < 100
    assert any("Postman" in t for t in rep.tips)


def test_tailor_reorders_and_bolds_without_inventing():
    rep = ats_report(CV, JOB, PROFILE)
    out = tailor_markdown(CV, JOB, rep, PROFILE)
    exp = [l for l in out.splitlines() if l.startswith("- ")][:3]
    assert "Organised team meetings" in exp[-1]   # least relevant bullet goes last
    assert "**Python**" in out
    assert "Cypress" not in out.split("<!-- Checklist")[0]  # gaps never enter the CV body
    original = {l.replace("**", "") for l in CV.splitlines() if l.strip()}
    body = [l.replace("**", "") for l in out.split("---")[0].splitlines() if l.strip() and not l.startswith("<!--")]
    assert set(body) <= original


def test_cli_tailor_with_posting(tmp_path):
    (tmp_path / "cv.md").write_text(CV)
    (tmp_path / "job.txt").write_text(JOB.description)
    out = tmp_path / "out"
    assert cli.main(["tailor", "--cv", str(tmp_path / "cv.md"), "--profile", str(tmp_path / "none.yaml"),
                     "--posting", str(tmp_path / "job.txt"), "--title", JOB.title, "--company", "Acme", "--url", JOB.url,
                     "--out", str(out), "--career-ops", str(tmp_path / "co")]) == 0
    drafts = list(out.glob("*.md"))
    assert len(drafts) == 1
    report = json.loads(next(out.glob("*.report.json")).read_text())
    assert report["keywords"] and "score" in report
    assert "Acme" in (tmp_path / "co" / "data" / "pipeline.md").read_text()


def test_career_ops_lines():
    assert career_ops_pipeline_lines([JOB]) == ["- [ ] https://example.com/1 | Acme | QA Automation Engineer (Python)"]


def test_read_cv_docx_and_rejects_binary(tmp_path):
    import pytest
    from docx import Document
    from job_radar.tailor import read_cv
    d = Document()
    d.add_heading("Experience", 1)
    d.add_paragraph("Built SQL reports", style="List Bullet")
    d.save(tmp_path / "cv.docx")
    text = read_cv(tmp_path / "cv.docx")
    assert "## Experience" in text and "- Built SQL reports" in text
    (tmp_path / "cv.md").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00")
    with pytest.raises(ValueError):
        read_cv(tmp_path / "cv.md")


def test_paused_by_flag_date_and_env(monkeypatch):
    from datetime import date
    from job_radar.cli import paused
    assert paused({}) == ""
    assert paused({"paused": True})
    assert paused({"pause_until": "2027-03-01"}, today=date(2027, 2, 1))
    assert paused({"pause_until": "2027-03-01"}, today=date(2027, 3, 2)) == ""
    monkeypatch.setenv("JOB_RADAR_PAUSED", "true")
    assert paused({}) == "JOB_RADAR_PAUSED"


def test_paused_run_searches_nothing(tmp_path, monkeypatch):
    from job_radar import pipeline
    monkeypatch.setattr(pipeline, "collect", lambda cfg: (_ for _ in ()).throw(AssertionError("searched")))
    (tmp_path / "c.yaml").write_text("paused: true\n")
    (tmp_path / "p.yaml").write_text("skills: [Python]\n")
    assert cli.main(["--config", str(tmp_path / "c.yaml"), "--profile", str(tmp_path / "p.yaml"), "--dry-run"]) == 0


def test_cv_file_gives_every_job_an_ats_score_in_the_digest(tmp_path):
    from job_radar import digest, pipeline
    (tmp_path / "cv.md").write_text(CV)
    prof = Profile.from_dict({"skills": [{"name": "Python"}, {"name": "Postman"}, {"name": "SQL"}],
                              "cv_file": "cv.md"}, base_dir=tmp_path)
    assert prof.cv_text
    job = Job("x", "2", JOB.title, "Acme", JOB.url, JOB.description)
    pipeline.analyze([job], prof)
    assert job.ats_score is not None and 0 < job.ats_score < 100
    assert job.cv_add == ["Postman"]
    block = digest.job_block(1, job, "es")
    assert f"Tu CV: {job.ats_score}%" in block and "agrega: Postman" in block
    assert digest.job_dict(job)["ats_score"] == job.ats_score
