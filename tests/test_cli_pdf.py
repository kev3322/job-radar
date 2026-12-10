"""`channels: [pdf]` end to end: real fixture jobs -> PDF in the chosen folder -> desktop notification."""
import json
from pathlib import Path

import yaml

from job_radar import cli, fx, pipeline
from job_radar.notify import desktop
from job_radar.sources.getonbrd import parse

ROOT = Path(__file__).resolve().parents[1]


def test_pdf_channel(tmp_path, monkeypatch):
    items = json.loads((ROOT / "tests/fixtures/getonbrd_sample.json").read_text())["data"]
    monkeypatch.setattr(pipeline, "collect", lambda cfg: [parse(i) for i in items])
    monkeypatch.setattr(fx, "resolve", lambda cfg: {"USD": 1.0, "CLP": 0.001, "COP": 0.00025})
    sent = []
    monkeypatch.setattr(desktop, "send", lambda n, path, lang: sent.append((n, path, lang)))
    cfg = {"channels": ["pdf"], "ui_language": "es", "pdf_folder": str(tmp_path / "PDFs"), "notify": True,
           "filters": {"min_score": 0}, "timezone": "UTC"}
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg))
    (tmp_path / "profile.yaml").write_text((ROOT / "examples/backend-qa-security-colombia/profile.yaml").read_text())
    monkeypatch.chdir(tmp_path)
    assert cli.main(["--config", "config.yaml", "--profile", "profile.yaml"]) == 0
    pdfs = list((tmp_path / "PDFs").glob("ofertas-*.pdf"))
    assert len(pdfs) == 1 and pdfs[0].read_bytes().startswith(b"%PDF")
    assert sent and sent[0][1] == pdfs[0] and sent[0][2] == "es"
    assert json.loads((tmp_path / "data/seen.json").read_text())  # sent jobs remembered


def test_same_job_from_another_board_not_sent_twice(tmp_path):
    from job_radar.models import Job
    from job_radar.store import SeenStore
    a = Job(source="linkedin", id="1", title="Analista Contable", company="Acme S.A.", url="u")
    b = Job(source="indeed", id="xyz", title="Analista  contable", company="ACME S.A.", url="v")
    seen = SeenStore(tmp_path / "seen.json")
    seen.add(a.key); seen.add(a.same_key); seen.save()
    again = SeenStore(tmp_path / "seen.json")
    assert b.key not in again and b.same_key in again
