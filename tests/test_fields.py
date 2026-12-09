"""job-radar is for any career: fields, search terms from the profile, the setup wizard."""

import json

import yaml

from job_radar import init, pipeline
from job_radar.fields import FIELDS, guess_fields, uses_tech_boards, vocab_for
from job_radar.models import Job
from job_radar.scoring import Profile, score_job
from job_radar.tailor import job_keywords
from job_radar.text import normalize

NURSE_JOB = Job(source="t", id="1", title="Enfermera asistencial - turno noche", company="Clínica Sol",
                url="https://example.org/1",
                description="Atención al paciente, administración de medicamentos, control de signos vitales. "
                            "Colegiatura vigente y curso de BLS. Disponibilidad para turnos.")


def nurse_profile():
    return Profile.from_dict({
        "fields": ["health"], "target_roles": ["enfermera", "técnica en enfermería"],
        "languages": {"es": "native"},
        "skills": [{"name": "Patient care", "level": "strong"}, {"name": "Vital signs", "level": "strong"},
                   {"name": "Medication administration", "level": "medium"}],
    })


def test_every_field_is_complete():
    for key, f in FIELDS.items():
        assert set(f["label"]) == {"en", "es", "pt"}, key
        assert f["roles"] and f["vocab"], key


def test_health_vocab_has_no_programming():
    v = vocab_for(["health"])
    assert "Patient care" in v and "Customer service" in v  # field + general skills
    assert "Python" not in v and "Java" not in v
    assert "Python" in vocab_for(None)  # old profiles keep the tech behaviour


def test_nurse_job_scored_and_keywords_from_health():
    p = nurse_profile()
    job = score_job(NURSE_JOB, p)
    assert job.score >= 50
    kws = job_keywords(NURSE_JOB, p)
    assert {"Patient care", "Vital signs", "Medication administration", "BLS / CPR"} <= set(kws)
    assert not {"Java", "QA", "Backend"} & set(kws)


def test_guess_fields_from_cv():
    cv = normalize("Licenciada en enfermería con experiencia en UCI, triaje, administración de medicamentos y bioseguridad.")
    assert guess_fields(cv)[0] == "health"
    assert guess_fields(normalize("Python, Django, Docker, AWS, SQL"))[0] == "tech"


def test_search_terms_come_from_roles():
    roles = ["enfermera", "tecnica en enfermeria"]
    assert pipeline.with_search_terms("remotive", {}, roles)["queries"] == roles
    assert pipeline.with_search_terms("jobicy", {}, roles)["tags"] == ["enfermera", "tecnica-en-enfermeria"]
    js = pipeline.with_search_terms("jobspy", {"search_defaults": {"location": "Bogotá, Colombia"}}, roles)
    assert [s["search_term"] for s in js["searches"]] == roles and js["searches"][0]["location"] == "Bogotá, Colombia"
    # explicit config wins
    assert pipeline.with_search_terms("remotive", {"queries": ["x"]}, roles)["queries"] == ["x"]
    assert pipeline.with_search_terms("weworkremotely", {}, [], ["customer_service"])["categories"] == ["remote-customer-support-jobs"]


def test_tech_boards_skipped_for_health():
    assert not uses_tech_boards(["health"]) and uses_tech_boards(["health", "tech"])
    cfg = {"search_terms": ["enfermera"], "_fields": ["health"],
           "sources": {"remoteok": {}, "getonbrd": {}, "remotive": {}, "weworkremotely": {}}}
    assert [n for n, _ in pipeline._tasks(cfg)] == ["remotive"]
    cfg["sources"]["getonbrd"] = {"enabled": True}
    assert "getonbrd" in [n for n, _ in pipeline._tasks(cfg)]


def test_no_terms_no_programming_queries():
    names = [n for n, _ in pipeline._tasks({"sources": {"remotive": {}}, "search_terms": []})]
    assert names == []  # skipped with a warning instead of searching "backend"


ANSWERS = {"lang": "es", "fields": ["health"], "roles": ["enfermera"], "skills": ["Patient care", "Excel avanzado"],
           "strong": ["Patient care"], "level": "2", "languages": {"es": "native"}, "country": "Colombia",
           "mode": "4", "city": "Bogotá", "min_salary": 0, "include_without_salary": True, "channels": ["email"]}


def test_init_build_onsite_health():
    profile, config = init.build(ANSWERS)
    assert profile["fields"] == ["health"] and profile["target_roles"] == ["enfermera"]
    assert profile["skills"][0] == {"name": "Patient care", "level": "strong"}
    assert profile["skills"][1]["aliases"] == ["excel avanzado"]
    f = config["filters"]
    assert f["modalities"] == ["hybrid", "onsite"] and f["onsite_locations"] == ["Bogotá", "Colombia"]
    assert config["sources"]["remoteok"] == {"enabled": False}
    assert config["sources"]["jobspy"]["search_defaults"]["location"] == "Bogotá, Colombia"
    assert config["search_terms"] == [] and config["channels"] == ["email"]


def test_init_main_writes_yaml(tmp_path):
    ans = tmp_path / "a.json"
    ans.write_text(json.dumps(ANSWERS), encoding="utf-8")
    prof, conf = tmp_path / "profile.yaml", tmp_path / "config.yaml"
    args = ["--answers", str(ans), "--profile", str(prof), "--config", str(conf)]
    assert init.main(args) == 0
    assert yaml.safe_load(prof.read_text(encoding="utf-8"))["target_roles"] == ["enfermera"]
    p = Profile.from_dict(yaml.safe_load(prof.read_text(encoding="utf-8")))
    assert "Patient care" in p.vocab
    assert init.main(args) == 1  # does not overwrite without --force
    assert init.main(args + ["--force"]) == 0


def test_parse_languages():
    assert init.parse_languages("es nativo, en B1, pt") == {"es": "native", "en": "B1", "pt": "B1"}


def test_local_now_timezone():
    from job_radar.cli import local_now
    assert local_now({"timezone": "America/Bogota"}).utcoffset().total_seconds() == -5 * 3600
    assert local_now({"timezone": "Not/AZone"}).utcoffset().total_seconds() == 0
