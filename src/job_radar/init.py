"""Setup wizard: `python -m job_radar init`.

Asks a few questions (in English, Spanish or Portuguese) and writes profile.yaml and config.yaml, so
anyone can start, whatever their career, or with no degree at all. Give it your CV (`--cv`) and it
suggests your field and the skills it finds there.

Non-interactive use (tests, scripts): `--answers answers.json` with the same keys as QUESTIONS.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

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

T = {
    "es": {
        "hello": "Hola. Te haré unas preguntas para armar tu perfil. Enter = usar el valor entre [corchetes].",
        "cv": "Ruta de tu CV (PDF, Word, .md o .txt), o Enter para saltar",
        "cv_read": "Leí tu CV. Campo probable: {f}. Skills encontradas: {s}",
        "cv_fail": "No pude leer el CV ({e}). Seguimos sin él.",
        "fields": "¿En qué campo(s) quieres trabajar? Escribe los números separados por coma",
        "roles": "¿Qué puestos buscas? Escríbelos como los escribe un empleador, separados por coma.\n  Ejemplos: {ex}",
        "skills": "Tus habilidades y herramientas reales, separadas por coma",
        "strong": "¿Cuáles de ellas dominas mejor? (separadas por coma, o Enter)",
        "level": "Experiencia: 1) sin experiencia / estudiante  2) junior (0-2 años)  3) intermedio (2-5)  4) senior (5+)",
        "langs": "Idiomas que hablas y nivel (ej.: es nativo, en B1)",
        "country": "¿En qué país vives?",
        "city": "¿En qué ciudad? (para trabajos presenciales)",
        "mode": "Modalidad: 1) solo remoto  2) remoto o híbrido  3) cualquiera  4) solo presencial o híbrido",
        "salary": "Sueldo mínimo en USD por mes (0 = sin mínimo). Se convierte desde la moneda de cada oferta",
        "nosal": "¿Mostrar ofertas que no publican sueldo? (s/n)",
        "channels": "¿Por dónde quieres los avisos? (telegram, email, discord, slack, webhook)",
        "exists": "{p} ya existe. Usa --force para reemplazarlo.",
        "done": "Listo: escribí {p} y {c}. Revisa los archivos y prueba con:  python -m job_radar --dry-run -v",
        "yes": ("s", "si", "sí", "y", "yes"),
    },
    "en": {
        "hello": "Hi. A few questions to build your profile. Enter = keep the value in [brackets].",
        "cv": "Path to your CV (PDF, Word, .md or .txt), or Enter to skip",
        "cv_read": "Read your CV. Likely field: {f}. Skills found: {s}",
        "cv_fail": "Could not read the CV ({e}). Going on without it.",
        "fields": "Which field(s) do you want to work in? Type the numbers, separated by commas",
        "roles": "Which jobs are you looking for? Write them as employers do, separated by commas.\n  Examples: {ex}",
        "skills": "Your real skills and tools, separated by commas",
        "strong": "Which of them do you master best? (comma separated, or Enter)",
        "level": "Experience: 1) none / student  2) junior (0-2 years)  3) mid (2-5)  4) senior (5+)",
        "langs": "Languages you speak and level (e.g. en native, es B1)",
        "country": "Which country do you live in?",
        "city": "Which city? (for on-site jobs)",
        "mode": "Work mode: 1) remote only  2) remote or hybrid  3) any  4) on-site or hybrid only",
        "salary": "Minimum salary in USD per month (0 = no minimum). Converted from each job's currency",
        "nosal": "Show jobs that do not post a salary? (y/n)",
        "channels": "Where do you want the alerts? (telegram, email, discord, slack, webhook)",
        "exists": "{p} already exists. Use --force to replace it.",
        "done": "Done: wrote {p} and {c}. Check them, then try:  python -m job_radar --dry-run -v",
        "yes": ("y", "yes", "s", "si"),
    },
    "pt": {
        "hello": "Olá. Algumas perguntas para montar seu perfil. Enter = manter o valor entre [colchetes].",
        "cv": "Caminho do seu CV (PDF, Word, .md ou .txt), ou Enter para pular",
        "cv_read": "Li seu CV. Área provável: {f}. Skills encontradas: {s}",
        "cv_fail": "Não consegui ler o CV ({e}). Seguimos sem ele.",
        "fields": "Em que área(s) você quer trabalhar? Digite os números separados por vírgula",
        "roles": "Quais vagas você procura? Escreva como os empregadores escrevem, separadas por vírgula.\n  Exemplos: {ex}",
        "skills": "Suas habilidades e ferramentas reais, separadas por vírgula",
        "strong": "Quais delas você domina melhor? (separadas por vírgula, ou Enter)",
        "level": "Experiência: 1) nenhuma / estudante  2) júnior (0-2 anos)  3) pleno (2-5)  4) sênior (5+)",
        "langs": "Idiomas que você fala e nível (ex.: pt nativo, en B1)",
        "country": "Em que país você mora?",
        "city": "Em que cidade? (para vagas presenciais)",
        "mode": "Modalidade: 1) só remoto  2) remoto ou híbrido  3) qualquer  4) só presencial ou híbrido",
        "salary": "Salário mínimo em USD por mês (0 = sem mínimo). Convertido da moeda de cada vaga",
        "nosal": "Mostrar vagas que não informam salário? (s/n)",
        "channels": "Onde você quer os alertas? (telegram, email, discord, slack, webhook)",
        "exists": "{p} já existe. Use --force para substituir.",
        "done": "Pronto: escrevi {p} e {c}. Revise e teste com:  python -m job_radar --dry-run -v",
        "yes": ("s", "sim", "y", "yes"),
    },
}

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
    fields = guess_fields(norm)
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
        "channels": a.get("channels") or ["telegram"],
        "max_per_digest": 15, "remember_days": 45, "paused": False, "pause_until": None,
        "dashboard_file": "web/jobs.json", "fx_live": True, "dashboard_url": None,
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


def _ask(t: dict, key: str, default="", **fmt) -> str:
    prompt = t[key].format(**fmt)
    shown = f" [{default}]" if default not in ("", None, []) else ""
    ans = input(f"\n? {prompt}{shown}\n> ").strip()
    return ans or (", ".join(default) if isinstance(default, list) else str(default or ""))


def interview(lang: str) -> dict:
    t = T[lang]
    print(t["hello"])
    a: dict = {"lang": lang}
    guess_f, guess_s = [], []
    cv = _ask(t, "cv")
    if cv:
        try:
            from .tailor import read_cv
            guess_f, guess_s = detect_from_cv(read_cv(cv))
            a["cv_file"] = cv
            print(t["cv_read"].format(f=", ".join(FIELDS[f]["label"][lang] for f in guess_f), s=", ".join(guess_s) or "-"))
        except Exception as e:  # keep going without the CV
            print(t["cv_fail"].format(e=e))
    keys = list(FIELDS)
    for i, k in enumerate(keys, 1):
        print(f"  {i:2d}) {FIELDS[k]['label'][lang]}")
    default_nums = [str(keys.index(f) + 1) for f in guess_f] or ["1"]
    nums = _split(_ask(t, "fields", default_nums))
    a["fields"] = [keys[int(n) - 1] for n in nums if n.isdigit() and 0 < int(n) <= len(keys)] or ["tech"]
    examples = ", ".join(r for f in a["fields"] for r in FIELDS[f]["roles"][:3])
    a["roles"] = _split(_ask(t, "roles", ex=examples))
    a["skills"] = _split(_ask(t, "skills", guess_s))
    a["strong"] = _split(_ask(t, "strong"))
    a["level"] = _ask(t, "level", "2")
    a["languages"] = parse_languages(_ask(t, "langs", {"es": "es nativo", "pt": "pt nativo", "en": "en native"}[lang]))
    a["country"] = _ask(t, "country")
    a["mode"] = _ask(t, "mode", "3")
    if a["mode"] != "1":
        a["city"] = _ask(t, "city")
    a["min_salary"] = int("".join(c for c in _ask(t, "salary", "0") if c.isdigit()) or 0)
    a["include_without_salary"] = _ask(t, "nosal", t["yes"][0]).lower() in t["yes"]
    a["channels"] = _split(_ask(t, "channels", "telegram"))
    return a


HEADER = {
    "profile": "# Created by `python -m job_radar init`. Edit freely: see the comments in the root profile.yaml.\n",
    "config": "# Created by `python -m job_radar init`. Edit freely: see the comments in the root config.yaml.\n",
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="job-radar init", description="Create profile.yaml and config.yaml by answering questions.")
    ap.add_argument("--lang", choices=list(T), help="language of the questions and of the alerts")
    ap.add_argument("--profile", default="profile.yaml")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--answers", help="JSON file with the answers (no questions asked)")
    ap.add_argument("--force", action="store_true", help="replace existing files")
    args = ap.parse_args(argv)

    if args.answers:
        answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    else:
        lang = args.lang or (input("Language / Idioma / Idioma: en, es, pt [es]\n> ").strip().lower() or "es")
        answers = interview(lang if lang in T else "en")
    lang = answers.get("lang", "en")
    for p in (args.profile, args.config):
        if Path(p).exists() and not args.force:
            print(T[lang]["exists"].format(p=p), file=sys.stderr)
            return 1
    profile, config = build(answers)
    class _Plain(yaml.SafeDumper):  # no &id001 anchors for lists used twice
        def ignore_aliases(self, data):
            return True

    dump = lambda d: yaml.dump(d, Dumper=_Plain, allow_unicode=True, sort_keys=False, width=110)
    Path(args.profile).write_text(HEADER["profile"] + dump(profile), encoding="utf-8")
    Path(args.config).write_text(HEADER["config"] + dump(config), encoding="utf-8")
    print(T[lang]["done"].format(p=args.profile, c=args.config))
    return 0
