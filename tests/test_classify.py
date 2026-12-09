from job_radar.classify import english_level, level_ok, modality_from_getonbrd, modality_from_text


def test_english_cefr_near_word():
    assert english_level("Requisitos: Nivel de inglés B2 para reuniones") == "B2"


def test_optional_mentions_do_not_raise_requirement():
    assert english_level("Inglés intermedio. Deseable inglés avanzado.") == "B1"


def test_multiple_languages_each_with_its_level():
    from job_radar.classify import required_languages
    assert required_languages("Inglés avanzado y portugués básico") == {"en": "C1", "pt": "A2"}
    assert required_languages("Inglês fluente") == {"en": "C1"}
    assert required_languages("Good spoken and written English") == {"en": "B2"}
    assert required_languages("Bilingüe") == {"en": "C1"}
    assert required_languages("Texto en alemán", ad_language="de") == {"de": "B1"}


def test_languages_ok_native_and_missing():
    from job_radar.classify import languages_ok
    assert languages_ok({"es": "C2", "en": "B2"}, {"es": "native", "en": "B2"})[0]
    assert not languages_ok({"pt": "B1"}, {"es": "native", "en": "C1"})[0]


def test_english_not_required():
    assert english_level("Experiencia con Python y Docker") is None


def test_english_ad_written_in_english_defaults_b2():
    assert english_level("We are looking for a backend dev", ad_language="en") == "B2"


def test_level_ok():
    assert level_ok(None, "B1")
    assert level_ok("B2", "B2")
    assert not level_ok("C1", "B2")


def test_modality_text():
    assert modality_from_text("Trabajo híbrido en Lima") == "hybrid"
    assert modality_from_text("100% remoto") == "remote"
    assert modality_from_text("Modalidad presencial") == "onsite"
    assert modality_from_text("Backend dev", is_remote=True) == "remote"
    assert modality_from_text("Backend dev") == "unknown"


def test_modality_getonbrd():
    assert modality_from_getonbrd(True, "fully_remote") == "remote"
    assert modality_from_getonbrd(False, "hybrid") == "hybrid"
    assert modality_from_getonbrd(False, "no_remote") == "onsite"
