"""Detects work mode and required languages (with CEFR level) from the posting text."""

from __future__ import annotations

import re

from .text import normalize

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

# Language names in English, Spanish and Portuguese (normalized: no accents).
LANGUAGE_NAMES: dict[str, str] = {
    "en": r"ingles|english",
    "pt": r"portugues|portuguese",
    "fr": r"frances|french|francais",
    "de": r"aleman|alemao|german|deutsch",
    "it": r"italiano|italian",
    "es": r"espanol|spanish|castellano|espanhol",
    "zh": r"chino|chinese|mandarin|chines",
    "ja": r"japones|japanese",
}
_ALL_NAMES = "|".join(LANGUAGE_NAMES.values())

# Level words in those three languages -> approximate CEFR level (most to least demanding).
_LEVEL_WORDS: list[tuple[str, str]] = [
    (r"nativ[oae]|native|lengua materna|mother tongue", "C2"),
    (r"fluid[oa]|fluente|fluent|fluency|bilingu[ea]|bilingual|avanzad[oa]|avancad[oa]|advanced|proficien(t|cy)", "C1"),
    (r"intermedio[- ]avanzado|intermediario[- ]avancado|upper[- ]intermediate|conversacional|conversational"
     r"|(good|clear|solid|strong) (spoken and written |written and spoken |command of |communication in )?$", "B2"),
    (r"intermedi[oa]|intermediario|intermediate", "B1"),
    (r"basic[oa]|basic|elemental", "A2"),
]
_CEFR = r"\b(a1|a2|b1|b2|c1|c2)\b"
_OPTIONAL = r"deseable|se valora|valorable|\bplus\b|nice to have|desirable|preferred|bonus|diferencial|desejavel"
_SPLIT = rf"[.;\n]|\b(?:{_ALL_NAMES})\b"


def _level_in(snippet: str) -> str | None:
    m = re.search(_CEFR, snippet)
    if m:
        return m.group(1).upper()
    for pattern, level in _LEVEL_WORDS:
        if re.search(pattern, snippet):
            return level
    return None


def required_languages(text: str, ad_language: str | None = None) -> dict[str, str]:
    """{"en": "B2", "pt": "B1"}: languages the posting requires, with the highest level mentioned.

    Mentions marked as optional ("nice to have", "deseable"...) are ignored. If the posting is
    written in a language it does not mention, B2 in that language is assumed (you must be able
    to read it and interview in it).
    """
    t = normalize(text)
    found: dict[str, str] = {}
    for code, names in LANGUAGE_NAMES.items():
        for m in re.finditer(rf"\b({names})\b", t):
            after = re.split(_SPLIT, t[m.end(): m.end() + 45])[0]
            before = re.split(_SPLIT, t[max(0, m.start() - 35): m.start()])[-1]
            if re.search(_OPTIONAL, f"{before} {after}"):
                continue  # "nice to have", "deseable"...: not a requirement
            level = _level_in(after) or _level_in(before) or "B1"  # no level given: assume intermediate
            if code not in found or LEVELS.index(level) > LEVELS.index(found[code]):
                found[code] = level
    # a bare "bilingual" in Latin American postings almost always means Spanish + English
    if "en" not in found and re.search(r"\bbilingu[ea]\b|\bbilingual\b", t):
        found["en"] = "C1"
    ad = (ad_language or "").lower()[:2]
    if ad in LANGUAGE_NAMES and ad not in found:
        found[ad] = "B2"
    return found


def english_level(text: str, ad_language: str | None = None) -> str | None:
    """Backwards compatibility: only the English level required."""
    return required_languages(text, ad_language).get("en")


def to_level(value: str | None) -> int:
    """'B2' -> 3; 'native' -> C2; unknown or None -> -1."""
    if not value:
        return -1
    v = str(value).strip().upper()
    if v in ("NATIVE", "NATIVO", "NATIVA", "C2+"):
        return LEVELS.index("C2")
    return LEVELS.index(v) if v in LEVELS else -1


def level_ok(required: str | None, mine: str | None) -> bool:
    if required is None:
        return True
    return to_level(required) <= to_level(mine)


def languages_ok(required: dict[str, str], mine: dict[str, str]) -> tuple[bool, str]:
    for code, level in required.items():
        if not level_ok(level, mine.get(code)):
            return False, f"{code.upper()} {level}"
    return True, ""


def modality_from_text(text: str, is_remote: bool | None = None) -> str:
    t = normalize(text)
    if re.search(r"\bhibrid[oa]\b|\bhybrid\b", t):
        return "hybrid"
    if is_remote or re.search(
        r"\bremot[oa]\b|\bremote\b|teletrabajo|home office|home based|work from home|trabalho remoto", t
    ):
        return "remote"
    if re.search(r"\bpresencial\b|\bon[- ]?site\b|in[- ]office", t):
        return "onsite"
    return "unknown"


def modality_from_getonbrd(remote: bool, remote_modality: str | None) -> str:
    rm = (remote_modality or "").lower()
    if "hybrid" in rm:
        return "hybrid"
    if rm == "no_remote" or (not remote and not rm):
        return "onsite"
    return "remote"


WORK_MODE = {"remote": "remote", "hybrid": "hybrid", "onsite": "onsite", "on-site": "onsite",
             "on_site": "onsite", "office": "onsite"}
