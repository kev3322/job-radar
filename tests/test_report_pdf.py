"""PDF report: valid file, clickable links, Latin-1 safe text, desktop notification commands."""
from datetime import datetime
from pathlib import Path

from job_radar import report_pdf
from job_radar.models import Job
from job_radar.notify import desktop


def jobs():
    a = Job(source="ashby:acme", id="1", title="QA Engineer — Remote 🚀", company="Acme “Labs”",
            url="https://jobs.ashbyhq.com/acme/123", modality="remote", countries=["Canada"],
            salary_min=60000, salary_max=80000, salary_currency="USD", salary_period="year",
            score=80, ats_score=70, priority=90, languages={"en": "B2"},
            matched_skills=["SQL"], missing_skills=["Go"], cv_add=["Jira"])
    b = Job(source="getonbrd", id="2", title="Contador Señor", company="Ñandú", url="https://example.org/j/2",
            modality="hybrid", location="Santiago, Chile", score=55)
    return [a, b]


CFG = {"filters": {"modalities": ["remote", "hybrid"], "min_salary_usd_month": 1500},
       "priorities": {"countries": ["United States", "Canada"], "usd": True}}


def test_clean_is_latin1():
    out = report_pdf.clean("QA — Remote 🚀 “x” ≈ 1 • ñ")
    out.encode("latin-1")
    assert "ñ" in out and "🚀" not in out


def test_build_pdf_with_links():
    data = report_pdf.build(jobs(), CFG, {"es": "native", "en": "B2"}, "es", datetime(2026, 12, 10, 8, 0))
    assert data.startswith(b"%PDF")
    assert b"https://jobs.ashbyhq.com/acme/123" in data and b"/URI" in data


def test_save_names_file_in_folder(tmp_path):
    cfg = {**CFG, "pdf_folder": str(tmp_path / "out")}
    for lang, stem in [("es", "ofertas"), ("pt", "vagas"), ("en", "jobs")]:
        path = report_pdf.save(jobs(), cfg, {}, lang, datetime(2026, 12, 10, 18, 5))
        assert path == tmp_path / "out" / f"{stem}-2026-12-10-18h05.pdf"
        assert path.read_bytes().startswith(b"%PDF")


def test_desktop_commands(tmp_path):
    pdf = tmp_path / "a b's.pdf"
    win = desktop.command("t", "b", pdf, "Windows")
    assert win[0] == "powershell" and "file:///" in win[-1] and "a%20b" in win[-1]
    mac = desktop.command('job "x"', "b", pdf, "Darwin")
    assert mac[0] == "osascript" and 'title "job \\"x\\""' in mac[-1]
