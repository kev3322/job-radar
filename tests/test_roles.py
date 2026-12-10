"""Job titles: typos, glued words and guessing the career field."""
from job_radar import webapp, wizard
from job_radar.roles import fields_for_roles, suggest


def test_suggest_fixes_typos_and_glued_words():
    assert suggest("enfermeraa") == "enfermera"
    assert suggest("auxiliarcontable") == "auxiliar contable"
    assert suggest("Contdor") == "Contador"                       # keeps the capital letter
    assert suggest("asistente adminstrativo") == "asistente administrativo"
    assert suggest("analista juniro") == "analista junior"         # swapped letters = one typo
    assert suggest("Psicóloga clínica infantl") == "Psicóloga clínica infantil"


def test_suggest_leaves_good_or_unknown_titles_alone():
    for title in ["enfermera", "Psicóloga clínica", "chofer", "QA tester", "piloto de drones", "mesero"]:
        assert suggest(title) is None, title


def test_fields_from_roles():
    assert fields_for_roles(["Psicóloga clínica"]) == ["psychology"]
    assert fields_for_roles(["chofer"]) == ["logistics_operations"]
    assert fields_for_roles(["ingeniero industrial"]) == ["industrial"]
    assert fields_for_roles(["piloto de drones"]) == []


def test_field_is_optional_and_guessed(tmp_path):
    a = wizard.defaults("es")
    a.update(roles=["psicóloga organizacional"], pdf_folder=str(tmp_path))
    profile, _ = wizard.make(a)
    assert profile["fields"] == ["psychology"]
    a.update(roles=["piloto de drones"])
    profile, cfg = wizard.make(a)
    assert profile["fields"] == ["other"] and cfg["search_terms"] == []  # searches with the typed titles


def test_page_sends_titles_and_keeps_empty_fields(tmp_path):
    st = webapp.State(tmp_path, schedule=False, lang="es")
    boot = webapp.boot(st)
    assert "enfermera" in boot["titles"]["health"] and boot["extraWords"]
    assert webapp.answers({"fields": [], "roles": ["x"]}, st)["fields"] == []
