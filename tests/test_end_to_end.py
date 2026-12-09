"""Real Get on Board jobs (trimmed) going through the whole analysis."""

import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from job_radar import pipeline
from job_radar.filters import passes
from job_radar.scoring import Profile
from job_radar.sources.getonbrd import parse

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 5, tzinfo=timezone.utc)


def load():
    items = json.loads((ROOT / "tests/fixtures/getonbrd_sample.json").read_text())["data"]
    profile = Profile.from_dict(yaml.safe_load((ROOT / "examples/backend-qa-security-colombia/profile.yaml").read_text()))
    return pipeline.analyze([parse(i) for i in items], profile), profile


def test_real_offers_analysis():
    jobs, _ = load()
    fren, hedge, magnet = jobs
    assert fren.modality == "remote" and fren.english_level is None
    assert "Python" in fren.matched_skills and "Kafka" in fren.missing_skills
    assert hedge.english_level == "B2"
    assert "Django" in hedge.missing_skills
    assert magnet.modality == "onsite"
    assert fren.score > 40  # backend title + Python/SQL/Git


def test_real_offers_with_repo_config():
    jobs, profile = load()
    cfg = yaml.safe_load((ROOT / "examples/backend-qa-security-colombia/config.yaml").read_text())
    f = {**cfg["filters"], "max_age_hours": None}
    result = {j.company: passes(j, f, profile.languages, NOW)[0] for j in jobs}
    assert result["Fren One"] is True
    assert result["Magnet"] is False  # on-site in Chile, outside Colombia


def test_all_example_configs_load_and_name_known_sources():
    from job_radar.pipeline import SOURCES
    for cfg_path in [ROOT / "config.yaml", *ROOT.glob("examples/*/config.yaml")]:
        cfg = yaml.safe_load(cfg_path.read_text())
        assert set(cfg.get("sources", {})) <= set(SOURCES), cfg_path
        prof = cfg_path.with_name("profile.yaml")
        assert Profile.from_dict(yaml.safe_load(prof.read_text())).skills, prof
