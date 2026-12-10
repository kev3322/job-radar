"""`job-radar setup`: the simplest way to start, for anyone, whatever their career.

Opens the assistant in your browser, served from this computer only (or asks in the terminal with `--terminal`, or when there is no screen):
your CV, what you look for, your priorities, the folder for the PDFs and how often to search. Then it
schedules the search on this computer. No email, no password, no account: each search writes a PDF
with clickable links, the match score and the % of each job's keywords that your CV has.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import local, wizard
from .fields import FIELDS
from .roles import suggest as suggest_role
from .wizard import COUNTRY_CHOICES, LANGS, MODES, T


def ask(prompt: str, default="") -> str:
    shown = f" [{default}]" if default not in ("", None) else ""
    ans = input(f"\n? {prompt}{shown}\n> ").strip().strip('"').strip("'")
    return ans or str(default or "")


def split(s: str) -> list[str]:
    return [x.strip() for x in str(s or "").replace(";", ",").split(",") if x.strip()]


def pick_ordered(prompt: str, options: list[str], labels: list[str], default: list[str], hint: str) -> list[str]:
    """Numbered options; the answer '2,1,Mexico' keeps that order and also accepts free names."""
    print(f"\n{prompt}\n  " + "   ".join(f"{i}) {l}" for i, l in enumerate(labels, 1)) + f"\n  ({hint})")
    nums = [str(options.index(d) + 1) if d in options else d for d in default]
    out = []
    for tok in split(ask("", ", ".join(nums))):
        val = options[int(tok) - 1] if tok.isdigit() and 0 < int(tok) <= len(options) else tok
        if val not in out:
            out.append(val)
    return out


def yes(t: dict, prompt: str, default: bool) -> bool:
    ans = ask(f"{prompt} ({t['yn']})", t["yes"][0] if default else "n")
    return ans.lower() in t["yes"]


def interview(lang: str, home: Path) -> dict:
    t = T[lang]
    a = wizard.defaults(lang)
    print(f"\n== {t['title']} ==\n{t['hello']}\n{t['enter']}")

    while True:  # CV
        path = ask(t["cv"] + " · Enter = " + t["cv_none"])
        if not path:
            break
        try:
            fields, skills = wizard.read_cv(path)
        except Exception as e:  # unreadable, too big, wrong type...
            print(t["cv_bad"].format(e=e))
            continue
        a.update(cv_file=path, fields=fields or a["fields"], skills=skills)
        print(t["cv_ok"].format(f=", ".join(FIELDS[f]["label"][lang] for f in fields) or "-", s=", ".join(skills) or "-"))
        break

    while not a["roles"]:
        a["roles"] = split(ask(t["roles"].format(ex=wizard.example_roles(a["fields"], lang))))
        if not a["roles"]:
            print(t["need_roles"])
    for i, role in enumerate(a["roles"]):  # typos and glued words: "enfermeraa", "auxiliarcontable"
        fix = suggest_role(role)
        if fix and yes(t, t["did_you"].format(a=role, b=fix), True):
            a["roles"][i] = fix
    keys = list(FIELDS)
    a["fields"] = [f for f in pick_ordered(t["fields"], keys, [FIELDS[k]["label"][lang] for k in keys],
                                           wizard.resolve_fields(a), t["pick_nums"]) if f in FIELDS]
    a["skills"] = split(ask(t["skills"], ", ".join(a["skills"])))
    print("\n" + t["level"] + ":  " + "   ".join(f"{k}) {v}" for k, v in t["levels"].items()))
    a["level"] = ask("", a["level"])
    a["languages"] = wizard.parse_languages(ask(t["langs"], wizard.languages_text(a["languages"], lang)))
    a["country"] = ask(t["country"])
    a["modes"] = [m for m in pick_ordered(t["modes"], MODES, [t[m] for m in MODES], a["modes"], t["pick_nums"])
                  if m in MODES] or ["remote"]
    if a["modes"] != ["remote"]:
        a["city"] = ask(t["city"])
    a["min_salary"] = int("".join(c for c in ask(t["salary"], "0") if c.isdigit()) or 0)
    a["include_without_salary"] = yes(t, t["nosal"], True)

    choices = COUNTRY_CHOICES[lang] + ([a["country"]] if a["country"] else [])
    a["prio_countries"] = pick_ordered(t["p_countries"], choices, choices, a["prio_countries"], t["pick_nums"])
    langs = list(dict.fromkeys(list(a["languages"]) + LANGS))
    a["prio_languages"] = pick_ordered(t["p_langs"], langs, [x.upper() for x in langs],
                                       list(a["languages"])[:2], t["pick_nums"])
    a["usd"] = yes(t, t["p_usd"], True)

    a["pdf_folder"] = ask(t["folder"], a["pdf_folder"])
    while True:
        when = ask(f"{t['when']}: {t['every']} (10) / {t['at']}", "10")
        try:
            if ":" in when or "," in when:
                a["at"], a["every"] = local.parse_times(when), None
            else:
                a["every"], a["at"] = float(when.replace(",", ".")), None
            break
        except ValueError as e:
            print(t["bad_times"].format(e=e))
    a["notify"] = yes(t, t["notify"], True)
    a["careerops"] = yes(t, t["careerops"], False)
    return a


def report(t: dict, out: dict) -> None:
    print("\n" + t["saved"].format(p=out["profile"], c=out["config"]))
    if out.get("schedule"):
        print(t["sched"].format(w=out["schedule"]))
    if out.get("schedule_error"):
        print(t["sched_fail"].format(e=out["schedule_error"]))


def terminal(lang: str, home: Path, schedule: bool) -> int:
    t = T[lang]
    a = interview(lang, home)
    out = wizard.finish(a, home, schedule)
    report(t, out)
    if a.get("careerops"):
        from . import careerops
        print("\n" + careerops.text(lang))
    if yes(t, t["run_now"], True):
        print(t["running"])
        code, pdf = wizard.run_now(home)
        if pdf:
            print(t["done"].format(n=pdf))
            try:
                wizard.open_path(pdf)
            except Exception:
                pass
        else:
            print(t["no_new"])
        return code
    return 0


def has_screen() -> bool:
    """A browser can be opened here (not an SSH session or a server without a desktop)."""
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="job-radar setup", description="CV, priorities, PDF folder and schedule.")
    ap.add_argument("--lang", choices=list(T))
    ap.add_argument("--terminal", action="store_true", help="ask in the terminal instead of opening a window")
    ap.add_argument("--home", default=".", help="folder where profile.yaml and config.yaml are saved")
    ap.add_argument("--no-schedule", action="store_true", help="save the files but do not schedule anything")
    args = ap.parse_args(argv)
    home = Path(args.home).resolve()
    home.mkdir(parents=True, exist_ok=True)

    if not args.terminal and has_screen():
        from .webapp import run as web_run
        return web_run(home, args.lang, not args.no_schedule)
    lang = args.lang or (input("Idioma / Language / Idioma: es, en, pt [es]\n> ").strip().lower() or "es")
    lang = lang if lang in T else "en"
    return terminal(lang, home, not args.no_schedule)


if __name__ == "__main__":
    sys.exit(main())
