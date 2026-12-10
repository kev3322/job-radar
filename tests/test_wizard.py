"""Local setup wizard: answers -> profile/config with pdf channel, priorities, schedule (no GUI needed)."""
import yaml

from job_radar import careerops, setup, wizard


def answers(tmp_path, **kw):
    a = wizard.defaults("es")
    a.update(roles=["Enfermera"], fields=["health"], skills=["Triaje"], country="Argentina",
             modes=["remote", "hybrid"], prio_countries=["Estados Unidos", "Canadá", "LATAM"],
             prio_languages=["es", "en"], pdf_folder=str(tmp_path / "PDFs"), min_salary=800, **kw)
    return a


def test_make_local_config(tmp_path):
    profile, cfg = wizard.make(answers(tmp_path))
    assert cfg["channels"] == ["pdf"] and cfg["notify"] is True and "dashboard_file" not in cfg
    assert cfg["filters"]["modalities"] == ["remote", "hybrid"] and cfg["filters"]["min_salary_usd_month"] == 800
    assert cfg["priorities"] == {"countries": ["Estados Unidos", "Canadá", "LATAM"], "modalities": ["remote", "hybrid"],
                                 "languages": ["es", "en"], "usd": True}
    assert list(cfg).index("priorities") == list(cfg).index("filters") + 1
    assert cfg["schedule"] == {"every_hours": 10.0} and profile["target_roles"] == ["Enfermera"]


def test_finish_writes_files_and_copies_cv(tmp_path):
    cv = tmp_path / "Mi CV.txt"
    cv.write_text("Enfermera con experiencia en triaje y UCI")
    out = wizard.finish(answers(tmp_path, cv_file=str(cv), at=["08:00", "18:00"]), tmp_path, schedule=False)
    prof = yaml.safe_load((tmp_path / "profile.yaml").read_text())
    cfg = yaml.safe_load((tmp_path / "config.yaml").read_text())
    assert prof["cv_file"] == "data/my_cv.txt" and (tmp_path / "data/my_cv.txt").exists()
    assert cfg["schedule"] == {"at": ["08:00", "18:00"]} and "schedule" not in out


def test_spanish_regions_in_priorities():
    from job_radar.models import Job
    from job_radar.priorities import country_position
    j = Job(source="t", id="1", title="x", company="c", url="u", countries=["Germany"])
    assert country_position(j, ["Estados Unidos", "Europa"]) == 1


def test_terminal_interview(tmp_path, monkeypatch):
    replies = iter(["",            # no CV
                    "Contdor, Analista contable",
                    "s",           # did you mean "contador"? yes
                    "",            # field: Enter = guessed from the job titles
                    "Excel, SAP", "2", "es nativo, en B1", "Chile",
                    "1",           # remote only
                    "1000", "s",
                    "1,2,Chile", "1", "s",
                    str(tmp_path / "out"), "8, 18:30", "n", "n"])
    monkeypatch.setattr("builtins.input", lambda *_: next(replies))
    a = setup.interview("es", tmp_path)
    assert a["roles"] == ["Contador", "Analista contable"] and a["modes"] == ["remote"]
    assert a["fields"] == ["finance_accounting"]
    assert a["prio_countries"] == ["Estados Unidos", "Canadá", "Chile"]
    assert a["at"] == ["08:00", "18:30"] and a["every"] is None and a["notify"] is False
    assert a["min_salary"] == 1000 and a["languages"] == {"es": "native", "en": "B1"}


def test_careerops_text_offline():
    txt = careerops.text("es", n=12345)
    assert "12,345" in txt and "npx @santifer/career-ops init" in txt and careerops.URL in txt
    assert "Estrellas" in careerops.text("es", n=None)
