"""What `job-radar setup` does, without any screen: answers -> profile.yaml + config.yaml + schedule.

Both faces of the wizard use it: the browser page (webapp.py + webui/) and the terminal (setup.py). Everything stays on
this computer: no email, no password, no account. Each search writes a PDF in the folder you choose.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from . import local
from .fields import FIELDS
from .init import HEADER, build, detect_from_cv, parse_languages

MODES = ["remote", "hybrid", "onsite"]
LANGS = ["es", "en", "pt", "fr", "de", "it"]
# Offered first for priorities: the US and Canada pay in dollars, then the big regions.
COUNTRY_CHOICES = {
    "es": ["Estados Unidos", "Canadá", "LATAM", "Europa", "Todo el mundo"],
    "en": ["United States", "Canada", "LATAM", "Europe", "Worldwide"],
    "pt": ["Estados Unidos", "Canadá", "LATAM", "Europa", "Qualquer lugar"],
}

T = {
    "es": {
        "title": "job-radar: ofertas de trabajo para ti",
        "hello": "Te preparo un PDF con las mejores ofertas nuevas, cada cuánto quieras, en la carpeta que elijas.\n"
                 "Sin correo, sin contraseñas, sin cuentas. Todo queda en tu computadora.",
        "cv": "Tu CV (PDF, Word, imagen o texto)", "cv_pick": "Elegir CV...", "cv_none": "Sin CV (no verás el % de tu CV)",
        "cv_ok": "Leí tu CV. Área: {f}. Habilidades: {s}", "cv_bad": "No pude leer ese archivo: {e}",
        "fields": "Tu área (opcional, ayuda a puntuar mejor; Enter = la que adivinamos)", "did_you": "¿Quisiste decir «{b}»? Escribiste «{a}».", "roles": "Puestos que buscas, separados por coma (ej. {ex})",
        "skills": "Tus habilidades, separadas por coma", "level": "Nivel",
        "levels": {"1": "Practicante / junior", "2": "Junior / intermedio", "3": "Intermedio / senior", "4": "Senior / líder"},
        "langs": "Idiomas que hablas y nivel (ej. es nativo, en B1)",
        "country": "País donde vives", "city": "Ciudad (para trabajos presenciales o híbridos)",
        "modes": "Modalidades que aceptas, en orden de preferencia",
        "salary": "Sueldo mínimo en USD al mes (0 = cualquiera). Es el único filtro de sueldo",
        "nosal": "Incluir ofertas que no publican sueldo",
        "p_countries": "Países o regiones que prefieres, en orden (los demás igual aparecen, más abajo)",
        "p_langs": "Idioma en el que prefieres trabajar, en orden", "p_usd": "Subir las ofertas que pagan en dólares",
        "folder": "Carpeta donde guardar los PDF", "open_folder": "Abrir carpeta", "folder_pick": "Elegir carpeta...",
        "when": "Cuándo buscar", "every": "Cada cuántas horas", "at": "A estas horas (ej. 08:00, 18:00)",
        "notify": "Avisarme con una notificación cuando haya un PDF nuevo",
        "careerops": "Quiero ver qué es career-ops (opcional, para crear o mejorar tu CV con IA)",
        "remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial",
        "add": "Agregar", "up": "Subir", "down": "Bajar", "remove": "Quitar", "back": "Atrás", "next": "Siguiente",
        "finish": "Guardar y programar", "run_now": "Buscar ahora (1 a 3 minutos)", "close": "Cerrar",
        "saved": "Listo. Guardé tu perfil en {p} y tu configuración en {c}.", "sched": "Horario: {w}",
        "sched_fail": "No pude programar la búsqueda automática ({e}). Puedes correr job-radar a mano.",
        "running": "Buscando ofertas... (puede tardar unos minutos)", "done": "Listo: {n}",
        "no_new": "Esta vez no hubo ofertas nuevas que pasen tus filtros. Volveré a buscar según tu horario.",
        "need_roles": "Escribe al menos un puesto que buscas.", "bad_times": "Horas no válidas: {e}",
        "yes": ["s", "si", "sí", "y", "yes"], "yn": "s/n", "enter": "Enter = usar lo que está entre [corchetes].",
        "pick_nums": "Escribe los números en orden, separados por coma. También puedes escribir otros nombres.",
    },
    "en": {
        "title": "job-radar: jobs for you",
        "hello": "I'll make a PDF with the best new jobs, as often as you want, in the folder you choose.\n"
                 "No email, no passwords, no accounts. Everything stays on your computer.",
        "cv": "Your CV (PDF, Word, image or text)", "cv_pick": "Choose CV...", "cv_none": "No CV (you won't see your CV %)",
        "cv_ok": "I read your CV. Field: {f}. Skills: {s}", "cv_bad": "I couldn't read that file: {e}",
        "fields": "Your field (optional, it helps scoring; Enter = our guess)", "did_you": "Did you mean “{b}”? You typed “{a}”.", "roles": "Jobs you are looking for, comma separated (e.g. {ex})",
        "skills": "Your skills, comma separated", "level": "Level",
        "levels": {"1": "Intern / junior", "2": "Junior / mid", "3": "Mid / senior", "4": "Senior / lead"},
        "langs": "Languages you speak and level (e.g. en native, es B1)",
        "country": "Country where you live", "city": "City (for on-site or hybrid jobs)",
        "modes": "Work modes you accept, in order of preference",
        "salary": "Minimum salary in USD per month (0 = any). It is the only salary filter",
        "nosal": "Include jobs that don't post a salary",
        "p_countries": "Countries or regions you prefer, in order (the rest still appear, lower down)",
        "p_langs": "Language you prefer to work in, in order", "p_usd": "Move jobs paid in US dollars up",
        "folder": "Folder for the PDFs", "open_folder": "Open folder", "folder_pick": "Choose folder...",
        "when": "When to search", "every": "Every how many hours", "at": "At these times (e.g. 08:00, 18:00)",
        "notify": "Show a notification when a new PDF is ready",
        "careerops": "Show me what career-ops is (optional, to create or improve your CV with AI)",
        "remote": "Remote", "hybrid": "Hybrid", "onsite": "On-site",
        "add": "Add", "up": "Up", "down": "Down", "remove": "Remove", "back": "Back", "next": "Next",
        "finish": "Save and schedule", "run_now": "Search now (1 to 3 minutes)", "close": "Close",
        "saved": "Done. Your profile is in {p} and your settings in {c}.", "sched": "Schedule: {w}",
        "sched_fail": "I couldn't schedule the automatic search ({e}). You can run job-radar by hand.",
        "running": "Searching jobs... (it can take a few minutes)", "done": "Done: {n}",
        "no_new": "No new jobs passed your filters this time. I'll search again on your schedule.",
        "need_roles": "Write at least one job you are looking for.", "bad_times": "Invalid times: {e}",
        "yes": ["y", "yes", "s", "si"], "yn": "y/n", "enter": "Enter = keep what is in [brackets].",
        "pick_nums": "Type the numbers in order, comma separated. You can also type other names.",
    },
    "pt": {
        "title": "job-radar: vagas para você",
        "hello": "Vou criar um PDF com as melhores vagas novas, quando você quiser, na pasta que você escolher.\n"
                 "Sem e-mail, sem senhas, sem contas. Tudo fica no seu computador.",
        "cv": "Seu currículo (PDF, Word, imagem ou texto)", "cv_pick": "Escolher currículo...",
        "cv_none": "Sem currículo (você não verá o % do currículo)",
        "cv_ok": "Li seu currículo. Área: {f}. Habilidades: {s}", "cv_bad": "Não consegui ler esse arquivo: {e}",
        "fields": "Sua área (opcional, ajuda a pontuar; Enter = o nosso palpite)", "did_you": "Você quis dizer «{b}»? Você escreveu «{a}».", "roles": "Vagas que você procura, separadas por vírgula (ex. {ex})",
        "skills": "Suas habilidades, separadas por vírgula", "level": "Nível",
        "levels": {"1": "Estágio / júnior", "2": "Júnior / pleno", "3": "Pleno / sênior", "4": "Sênior / líder"},
        "langs": "Idiomas que você fala e nível (ex. pt nativo, en B1)",
        "country": "País onde você mora", "city": "Cidade (para vagas presenciais ou híbridas)",
        "modes": "Modalidades que você aceita, em ordem de preferência",
        "salary": "Salário mínimo em USD por mês (0 = qualquer). É o único filtro de salário",
        "nosal": "Incluir vagas que não informam salário",
        "p_countries": "Países ou regiões que você prefere, em ordem (os outros também aparecem, mais abaixo)",
        "p_langs": "Idioma em que prefere trabalhar, em ordem", "p_usd": "Subir as vagas pagas em dólares",
        "folder": "Pasta para os PDFs", "open_folder": "Abrir pasta", "folder_pick": "Escolher pasta...",
        "when": "Quando buscar", "every": "A cada quantas horas", "at": "Nestes horários (ex. 08:00, 18:00)",
        "notify": "Me avisar com uma notificação quando houver um PDF novo",
        "careerops": "Quero ver o que é o career-ops (opcional, para criar ou melhorar seu currículo com IA)",
        "remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial",
        "add": "Adicionar", "up": "Subir", "down": "Descer", "remove": "Remover", "back": "Voltar", "next": "Próximo",
        "finish": "Salvar e agendar", "run_now": "Buscar agora (1 a 3 minutos)", "close": "Fechar",
        "saved": "Pronto. Seu perfil está em {p} e suas configurações em {c}.", "sched": "Horário: {w}",
        "sched_fail": "Não consegui agendar a busca automática ({e}). Você pode rodar o job-radar manualmente.",
        "running": "Buscando vagas... (pode levar alguns minutos)", "done": "Pronto: {n}",
        "no_new": "Desta vez nenhuma vaga nova passou nos seus filtros. Vou buscar de novo no seu horário.",
        "need_roles": "Escreva pelo menos uma vaga que você procura.", "bad_times": "Horários inválidos: {e}",
        "yes": ["s", "sim", "y", "yes"], "yn": "s/n", "enter": "Enter = manter o que está entre [colchetes].",
        "pick_nums": "Digite os números em ordem, separados por vírgula. Também pode digitar outros nomes.",
    },
}


def default_folder(lang: str) -> str:
    docs = Path.home() / "Documents"
    base = docs if docs.is_dir() else Path.home()
    return str(base / {"es": "Ofertas job-radar", "pt": "Vagas job-radar"}.get(lang, "job-radar jobs"))


def defaults(lang: str) -> dict:
    """Starting answers: remote first, US/Canada first, every 10 hours, notifications on."""
    return {"lang": lang, "cv_file": None, "fields": [], "roles": [], "skills": [], "level": "2",
            "languages": {"es": "native"} if lang == "es" else {"pt": "native"} if lang == "pt" else {"en": "native"},
            "country": "", "city": "", "modes": ["remote", "hybrid"], "min_salary": 0, "include_without_salary": True,
            "prio_countries": COUNTRY_CHOICES[lang][:3], "prio_languages": [lang] if lang != "en" else ["en"],
            "usd": True, "pdf_folder": default_folder(lang), "every": 10.0, "at": None, "notify": True}


def languages_text(langs: dict, lang: str) -> str:
    """{"es": "native", "en": "B1"} -> "es nativo, en B1" in the wizard's language."""
    native = {"es": "nativo", "pt": "nativo"}.get(lang, "native")
    return ", ".join(f"{k} {native if v == 'native' else v}" for k, v in langs.items())


def read_cv(path: str) -> tuple[list[str], list[str]]:
    """(guessed fields, skills found) from a CV file. Raises when it cannot be read."""
    from .tailor import read_cv as _read
    return detect_from_cv(_read(path))


def example_roles(fields: list[str], lang: str) -> str:
    from .roles import TITLES
    if not fields:
        return {"es": "enfermera, contador, vendedora", "pt": "enfermeira, contador, vendedora"}.get(
            lang, "nurse, accountant, sales executive")
    if lang == "en":
        return ", ".join(r for f in fields for r in FIELDS[f]["roles"][:2])
    return ", ".join(r for f in fields for r in TITLES.get(f, [])[:2])


def resolve_fields(a: dict) -> list[str]:
    """The fields the person picked; if none, guessed from the CV and the job titles; else "other"."""
    from .roles import fields_for_roles
    chosen = [f for f in a.get("fields") or [] if f in FIELDS]
    if chosen:
        return chosen
    guessed = []
    if a.get("cv_file"):
        try:
            guessed = read_cv(a["cv_file"])[0]
        except Exception:
            pass
    guessed = list(dict.fromkeys(guessed + fields_for_roles(a.get("roles") or [])))
    return guessed[:3] or ["other"]


def keep_cv(src: str | Path, home: Path) -> str:
    """Copies the CV into data/ (git ignores it) so moving or renaming the original breaks nothing."""
    src = Path(src)
    dst = home / "data" / f"my_cv{src.suffix.lower()}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != dst.resolve():
        shutil.copyfile(src, dst)
    return str(Path("data") / dst.name)


def make(a: dict) -> tuple[dict, dict]:
    """answers -> (profile, config) for local use: PDF in a folder, no accounts, no secrets."""
    modes = [m for m in a.get("modes") or [] if m in MODES] or ["remote"]
    profile, config = build({**a, "fields": resolve_fields(a), "mode": None, "modes": modes})
    config["channels"] = ["pdf"]
    config["pdf_folder"] = a.get("pdf_folder") or default_folder(a.get("lang", "en"))
    config["notify"] = bool(a.get("notify", True))
    config["timezone"] = "local"  # this computer's clock
    config["schedule"] = {"at": a["at"]} if a.get("at") else {"every_hours": float(a.get("every") or 10)}
    config["priorities"] = {"countries": list(a.get("prio_countries") or []), "modalities": modes,
                            "languages": list(a.get("prio_languages") or []), "usd": bool(a.get("usd", True))}
    # priorities go right after filters, so the file reads in the same order as the wizard
    ordered = {}
    for k, v in config.items():
        if k != "priorities":
            ordered[k] = v
        if k == "filters":
            ordered["priorities"] = config["priorities"]
    return profile, ordered


def write(profile: dict, config: dict, home: Path, profile_name="profile.yaml", config_name="config.yaml") -> tuple[Path, Path]:
    import yaml

    class _Plain(yaml.SafeDumper):
        def ignore_aliases(self, data):
            return True
    dump = lambda d: yaml.dump(d, Dumper=_Plain, allow_unicode=True, sort_keys=False, width=110)
    p, c = home / profile_name, home / config_name
    p.write_text(HEADER["profile"] + dump(profile), encoding="utf-8")
    c.write_text(HEADER["config"] + dump(config), encoding="utf-8")
    return p, c


def finish(a: dict, home: str | Path = ".", schedule: bool = True) -> dict:
    """Saves everything and installs the schedule. Returns {'profile','config','schedule'|'schedule_error'}."""
    home = Path(home).resolve()
    if a.get("cv_file"):
        a = {**a, "cv_file": keep_cv(a["cv_file"], home)}
    profile, config = make(a)
    p, c = write(profile, config, home)
    out = {"profile": str(p), "config": str(c)}
    if schedule:
        try:
            out["schedule"] = local.schedule(a.get("every"), home=home, at=a.get("at"))
        except Exception as e:  # no cron, no permission...: the files are still good
            out["schedule_error"] = str(e)
    return out


def run_now(home: str | Path = ".") -> tuple[int, Path | None]:
    """One search right now. Returns (exit code, newest PDF or None)."""
    from .cli import main as cli_main
    home = Path(home).resolve()
    before = time_ns()
    code = cli_main(["--home", str(home)])
    import yaml
    cfg = yaml.safe_load((home / "config.yaml").read_text(encoding="utf-8")) or {}
    folder = Path(cfg.get("pdf_folder") or "reports").expanduser()
    if not folder.is_absolute():
        folder = home / folder
    pdfs = [f for f in folder.glob("*.pdf") if f.stat().st_mtime_ns >= before] if folder.is_dir() else []
    return code, max(pdfs, key=lambda f: f.stat().st_mtime_ns) if pdfs else None


def time_ns() -> int:
    import time
    return time.time_ns() - 2_000_000_000  # 2 s of slack for coarse file-system clocks


def open_path(path: str | Path) -> None:
    """Opens a file or folder with the system's default app."""
    import platform
    import subprocess
    path = str(path)
    if platform.system() == "Windows":
        os.startfile(path)  # type: ignore[attr-defined]
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


__all__ = ["T", "MODES", "LANGS", "COUNTRY_CHOICES", "defaults", "read_cv", "make", "write", "finish", "run_now",
           "parse_languages", "open_path", "example_roles"]
