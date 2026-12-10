"""Answers -> profile.yaml and config.yaml dictionaries (used by the setup assistant in wizard.py).

Also guesses your field and skills from a CV, and reads "es nativo, en B1" style language lists.
"""

from __future__ import annotations


from . import geo
from .fields import FIELDS
from .text import contains_term, normalize

LATAM = {"ar", "bo", "br", "cl", "co", "cr", "cu", "do", "ec", "gt", "hn", "mx", "ni", "pa", "pe", "py",
         "sv", "uy", "ve", "pr"}
# Countries Indeed (through JobSpy) knows, by their English name
INDEED = {"argentina", "australia", "austria", "belgium", "brazil", "canada", "chile", "colombia", "costa rica",
          "czech republic", "denmark", "ecuador", "egypt", "finland", "france", "germany", "greece", "india",
          "indonesia", "ireland", "israel", "italy", "japan", "malaysia", "mexico", "netherlands", "new zealand",
          "nigeria", "norway", "pakistan", "panama", "peru", "philippines", "poland", "portugal", "romania",
          "saudi arabia", "singapore", "south africa", "spain", "sweden", "switzerland", "thailand", "turkey",
          "ukraine", "united kingdom", "united states", "uruguay", "venezuela", "vietnam"}
INDEED_ALIAS = {"united kingdom": "uk", "united states": "usa"}

LEVEL_WORDS = {"native": "native", "nativo": "native", "nativa": "native", "materno": "native", "materna": "native"}
SENIORITY = {"1": (["intern", "junior"], ["senior", "sr", "lead", "principal", "staff", "manager", "head", "director", "jefe", "gerente"]),
             "2": (["intern", "junior", "middle"], ["senior", "sr", "lead", "principal", "staff", "head", "director", "gerente"]),
             "3": (["junior", "middle", "senior"], ["principal", "head", "director"]),
             "4": (["middle", "senior", "lead"], ["intern", "trainee", "practicante", "pasante", "estagio", "estagiario"])}
MODES = {"1": ["remote"], "2": ["remote", "hybrid"], "3": ["remote", "hybrid", "onsite"], "4": ["hybrid", "onsite"]}


def _split(s: str) -> list[str]:
    return [x.strip() for x in str(s or "").replace(";", ",").split(",") if x.strip()]


def parse_languages(s: str) -> dict[str, str]:
    """'es nativo, en B1' -> {'es': 'native', 'en': 'B1'}"""
    out = {}
    for part in _split(s):
        bits = part.split()
        if not bits:
            continue
        code = bits[0].lower()[:2]
        level = bits[1] if len(bits) > 1 else "B1"
        out[code] = LEVEL_WORDS.get(normalize(level), level.upper())
    return out


def detect_from_cv(text: str) -> tuple[list[str], list[str]]:
    """(likely fields, skills found) for a CV."""
    from .fields import guess_fields
    norm = normalize(text)
    fields = guess_fields(norm, fallback=[])
    found = []
    for f in fields:
        for name, aliases in FIELDS[f]["vocab"].items():
            if name not in found and any(contains_term(norm, a) for a in aliases):
                found.append(name)
    return fields, found[:25]


def build(a: dict) -> tuple[dict, dict]:
    """answers -> (profile, config) dictionaries."""
    fields = a["fields"]
    strong = {normalize(x) for x in a.get("strong", [])}
    skills = []
    for s in a.get("skills", []):
        item = {"name": s, "level": "strong" if normalize(s) in strong else "medium"}
        if not any(s in FIELDS[f]["vocab"] for f in fields):
            item["aliases"] = [s.lower()]
        skills.append(item)
    profile = {"fields": fields, "target_roles": a["roles"], "languages": a["languages"], "skills": skills}
    if a.get("cv_file"):
        profile["cv_file"] = a["cv_file"]

    codes = geo.to_codes([a["country"]]) if a.get("country") else []
    code = codes[0] if codes else None
    modes = a.get("modes") or MODES.get(str(a.get("mode", "3")), MODES["3"])
    seniority, exclude = SENIORITY.get(str(a.get("level", "2")), SENIORITY["2"])
    names = geo._table().get(code, []) if code else []
    english = next((n.lower() for n in names if n.lower() in INDEED), None)
    remote_allowed = ([a["country"]] if a.get("country") else []) + (["LATAM", "Latin America", "Americas"] if code in LATAM else []) \
        + ["Worldwide", "Anywhere", "Global", "Remote", "Remoto"]
    onsite = "onsite" in modes or "hybrid" in modes

    sources: dict = {
        "freehire": {"countries": [code] if code and remote_allowed and modes != ["remote"] else [],
                     "work_mode": modes, "seniority": seniority, "posted_within_days": 3, "limit": 50},
        "workable": {"locations": [a["country"]] if onsite and a.get("country") else []},
        "jobgether": {}, "remotive": {},
        "himalayas": {"country": a.get("country")} if a.get("country") else {},
        "jobicy": {"geo": "latam" if code in LATAM else None},
        "getonbrd": {}, "remoteok": {}, "weworkremotely": {"categories": []},
        # ~90 tech/AI companies from career-ops (by @santifer), read through their public ATS APIs
        "company_boards": {"lists": ["career-ops"]} if "tech" in fields else {"enabled": False},
    }
    if onsite and english:
        city = a.get("city") or ""
        sources["jobspy"] = {"enabled": True, "defaults": {"results_wanted": 20, "hours_old": 48},
                             "search_defaults": {"location": ", ".join(x for x in [city, a["country"]] if x),
                                                 "country_indeed": INDEED_ALIAS.get(english, english)}}
    if modes == ["hybrid", "onsite"]:
        for k in ("jobgether", "remotive", "himalayas", "jobicy", "remoteok", "weworkremotely"):
            sources[k] = {"enabled": False}

    config = {
        "ui_language": a.get("lang", "en"),
        "channels": ["pdf"],
        "max_per_digest": 30, "remember_days": 45, "paused": False, "pause_until": None,
        "fx_live": True,
        "fx_to_usd": {},
        "filters": {
            "modalities": modes, "include_unknown_modality": True,
            "onsite_locations": [x for x in [a.get("city"), a.get("country")] if x] if onsite else [],
            "remote_allowed": remote_allowed if "remote" in modes else [],
            "min_salary_usd_month": int(a.get("min_salary") or 0),
            "include_without_salary": bool(a.get("include_without_salary", True)),
            "respect_languages": True, "max_age_hours": 72, "min_score": 30,
            "include_title_words": [], "exclude_title_words": exclude, "exclude_companies": [],
        },
        "search_terms": [],
        "sources": sources,
    }
    return profile, config


HEADER = {
    "profile": "# Created by `job-radar setup`. Edit freely: see the comments in the root profile.yaml.\n",
    "config": "# Created by `job-radar setup`. Edit freely: see the comments in the root config.yaml.\n",
}
