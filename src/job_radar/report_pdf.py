"""PDF report: the new jobs of one search, saved in a folder you choose (channel `pdf`).

    channels: [pdf]
    pdf_folder: ~/Documents/job-radar      # created if missing
    notify: true                           # desktop notification when a new PDF is ready

Page 1: how many jobs, when, your filters and priorities, and a summary table (job, company, match,
CV %, priority, salary in USD). Then one card per job: what you have, what is missing, what to add to your
CV (only if true) and the clickable link to apply. Every link opens the posting in your browser.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from pathlib import Path

from fpdf import FPDF

from .digest import usd_text
from .models import Job

T = {
    "es": {"title": "{n} ofertas nuevas para ti", "made": "Generado el {d}", "filters": "Tus filtros",
           "prio": "Tus prioridades (ordenan, no ocultan)", "none": "ninguna", "summary": "Resumen",
           "job": "Puesto", "company": "Empresa", "where": "Lugar / modalidad", "match": "Match", "cv": "CV",
           "prio_s": "Prior.", "salary": "USD/mes", "have": "Tienes", "missing": "Te falta",
           "add": "Agrega a tu CV (solo si es verdad)", "top": "Súbelo en tu CV", "langs": "Idiomas que pide", "no_langs": "ninguno extra",
           "apply": "Postular (abre en tu navegador)", "source": "Fuente", "no_salary": "no publicado",
           "salary_l": "Sueldo", "remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial", "unknown": "No indicada",
           "f_modes": "Modalidad", "f_min": "Sueldo mínimo", "f_langs": "Tus idiomas", "f_exclude": "Excluye títulos con",
           "p_countries": "Países", "p_modes": "Modalidad", "p_langs": "Idioma", "p_usd": "Pago en USD primero",
           "yes": "sí", "legend": "Match = cuánto encaja con tu perfil (1-100). CV = % de palabras clave de la oferta que tu CV menciona. "
                     "Prior. = cuánto encaja con tus prioridades.", "page": "Página {p}"},
    "en": {"title": "{n} new jobs for you", "made": "Generated on {d}", "filters": "Your filters",
           "prio": "Your priorities (they order, never hide)", "none": "none", "summary": "Summary",
           "job": "Job", "company": "Company", "where": "Place / mode", "match": "Match", "cv": "CV",
           "prio_s": "Prio.", "salary": "USD/mo", "have": "You have", "missing": "Missing",
           "add": "Add to your CV (only if true)", "top": "Move it up in your CV", "langs": "Languages required", "no_langs": "none extra",
           "apply": "Apply (opens in your browser)", "source": "Source", "no_salary": "not posted",
           "salary_l": "Salary", "remote": "Remote", "hybrid": "Hybrid", "onsite": "On-site", "unknown": "Not stated",
           "f_modes": "Work mode", "f_min": "Minimum salary", "f_langs": "Your languages", "f_exclude": "Excludes titles with",
           "p_countries": "Countries", "p_modes": "Work mode", "p_langs": "Language", "p_usd": "USD pay first",
           "yes": "yes", "legend": "Match = how well it fits your profile (1-100). CV = % of the job's keywords your CV mentions. "
                     "Prio. = how well it fits your priorities.", "page": "Page {p}"},
    "pt": {"title": "{n} vagas novas para você", "made": "Gerado em {d}", "filters": "Seus filtros",
           "prio": "Suas prioridades (ordenam, não ocultam)", "none": "nenhuma", "summary": "Resumo",
           "job": "Vaga", "company": "Empresa", "where": "Local / modalidade", "match": "Match", "cv": "CV",
           "prio_s": "Prior.", "salary": "USD/mês", "have": "Você tem", "missing": "Falta",
           "add": "Adicione ao CV (só se for verdade)", "top": "Suba no seu CV", "langs": "Idiomas exigidos", "no_langs": "nenhum extra",
           "apply": "Candidatar-se (abre no navegador)", "source": "Fonte", "no_salary": "não informado",
           "salary_l": "Salário", "remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial", "unknown": "Não informada",
           "f_modes": "Modalidade", "f_min": "Salário mínimo", "f_langs": "Seus idiomas", "f_exclude": "Exclui títulos com",
           "p_countries": "Países", "p_modes": "Modalidade", "p_langs": "Idioma", "p_usd": "Pagamento em USD primeiro",
           "yes": "sim", "legend": "Match = quanto combina com seu perfil (1-100). CV = % das palavras-chave da vaga no seu CV. "
                     "Prior. = quanto combina com suas prioridades.", "page": "Página {p}"},
}
KEY_W = 60  # mm; wide enough for the longest label in es/en/pt
BLUE, INK, GREY, LIGHT = (34, 80, 217), (15, 23, 42), (100, 116, 139), (238, 242, 255)
GREEN, AMBER = (22, 128, 61), (180, 83, 9)


def clean(text: str | None) -> str:
    """The built-in PDF fonts know Latin-1 only (enough for es/pt/en): drop emoji and the like."""
    s = str(text or "")
    s = s.replace("—", "-").replace("–", "-").replace("“", '"').replace("”", '"').replace("’", "'").replace("…", "...")
    s = s.replace("≈", "~").replace("•", "-")
    out = []
    for ch in s:
        try:
            ch.encode("latin-1")
            out.append(ch)
        except UnicodeEncodeError:
            base = unicodedata.normalize("NFKD", ch).encode("latin-1", "ignore").decode("latin-1")
            out.append(base)
    return re.sub(r"\s+", " ", "".join(out)).strip()


class _Doc(FPDF):
    def __init__(self, t: dict):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.t = t
        self.set_auto_page_break(auto=True, margin=15)
        self.set_margins(14, 14, 14)

    def footer(self):
        self.set_y(-11)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*GREY)
        self.cell(0, 5, clean(f"job-radar  ·  {self.t['page'].format(p=self.page_no())}"), align="C")


def _mode(job: Job, t: dict) -> str:
    return t.get(job.modality, t["unknown"])


def _place(job: Job) -> str:
    return clean(job.location or ", ".join(job.countries[:3]))[:40]


def _usd(job: Job, t: dict) -> str:
    v = usd_text(job)
    return v if v else "-"


def _section(pdf: _Doc, title: str) -> None:
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*BLUE)
    pdf.cell(0, 7, clean(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*INK)


def _kv(pdf: _Doc, key: str, value: str) -> None:
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(KEY_W, 5, clean(key))
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, clean(value) or "-", new_x="LMARGIN", new_y="NEXT")


def _cover(pdf: _Doc, jobs: list[Job], cfg: dict, profile_langs: dict, when: datetime) -> None:
    t = pdf.t
    pdf.add_page()
    pdf.set_fill_color(*BLUE)
    pdf.rect(0, 0, 210, 30, style="F")
    pdf.set_xy(14, 9)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 8, clean(t["title"].format(n=len(jobs))), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_x(14)
    pdf.cell(0, 6, clean(t["made"].format(d=when.strftime("%d/%m/%Y %H:%M"))), new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(36)
    pdf.set_text_color(*INK)

    f = cfg.get("filters") or {}
    _section(pdf, t["filters"])
    _kv(pdf, t["f_modes"], ", ".join(t.get(m, m) for m in f.get("modalities") or []) or t["none"])
    _kv(pdf, t["f_min"], f"{f['min_salary_usd_month']} USD" if f.get("min_salary_usd_month") else t["none"])
    _kv(pdf, t["f_langs"], ", ".join(f"{k.upper()} {v}" for k, v in (profile_langs or {}).items()) or t["none"])
    if f.get("exclude_title_words"):
        _kv(pdf, t["f_exclude"], ", ".join(f["exclude_title_words"]))
    p = cfg.get("priorities") or {}
    _section(pdf, t["prio"])
    _kv(pdf, t["p_countries"], " > ".join(p.get("countries") or []) or t["none"])
    _kv(pdf, t["p_modes"], " > ".join(t.get(m, m) for m in p.get("modalities") or []) or t["none"])
    _kv(pdf, t["p_langs"], " > ".join(x.upper() for x in p.get("languages") or []) or t["none"])
    if p.get("usd"):
        _kv(pdf, t["p_usd"], t["yes"])

    _section(pdf, t["summary"])
    cols = [(8, "#"), (62, t["job"]), (38, t["company"]), (14, t["match"]), (12, t["cv"]), (14, t["prio_s"]), (34, t["salary"])]
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_fill_color(*LIGHT)
    for w, h in cols:
        pdf.cell(w, 7, clean(h), border=0, fill=True)
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    for i, j in enumerate(jobs, 1):
        if pdf.get_y() > 270:
            pdf.add_page()
        y = pdf.get_y()
        pdf.set_text_color(*GREY)
        pdf.cell(8, 6, str(i))
        pdf.set_text_color(*BLUE)
        pdf.cell(62, 6, clean(j.title)[:44], link=j.url)
        pdf.set_text_color(*INK)
        pdf.cell(38, 6, clean(j.company)[:26])
        pdf.cell(14, 6, str(j.score))
        pdf.cell(12, 6, "-" if j.ats_score is None else f"{j.ats_score}%")
        pdf.cell(14, 6, str(j.priority) if j.priority else "-")
        pdf.cell(34, 6, clean(_usd(j, t))[:24], new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(226, 232, 240)
        pdf.line(14, y + 6, 196, y + 6)
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*GREY)
    pdf.multi_cell(0, 4, clean(t["legend"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*INK)


def _card(pdf: _Doc, i: int, j: Job) -> None:
    t = pdf.t
    if pdf.get_y() > 235:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*BLUE)
    pdf.multi_cell(0, 6, clean(f"{i}. {j.title}"), link=j.url, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*INK)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, clean(f"{j.company}  ·  {_mode(j, t)}  ·  {_place(j) or '-'}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 9)
    badges = f"{t['match']} {j.score}/100"
    if j.ats_score is not None:
        badges += f"   ·   {t['cv']} {j.ats_score}%"
    if j.priority:
        badges += f"   ·   {t['prio_s']} {j.priority}"
    pdf.set_text_color(*GREEN)
    pdf.cell(0, 5, clean(badges), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*INK)
    if j.salary_min or j.salary_max:
        lo, hi = j.salary_min, j.salary_max
        rng = f"{lo:,.0f} - {hi:,.0f}" if lo and hi and lo != hi else f"{(hi or lo):,.0f}"
        sal = f"{rng} {j.salary_currency or ''} {j.salary_period or ''}".strip()
        usd = usd_text(j)
        if usd and (j.salary_currency or "").upper() != "USD":
            sal += f"  (~ {usd})"
    else:
        sal = t["no_salary"]
    _kv(pdf, t["salary_l"], sal)
    _kv(pdf, t["langs"], ", ".join(f"{k.upper()} {v}" for k, v in j.languages.items()) or t["no_langs"])
    if j.matched_skills:
        _kv(pdf, t["have"], ", ".join(j.matched_skills[:12]))
    if j.missing_skills:
        pdf.set_text_color(*AMBER)
        _kv(pdf, t["missing"], ", ".join(j.missing_skills[:12]))
        pdf.set_text_color(*INK)
    if j.cv_add:
        _kv(pdf, t["add"], ", ".join(j.cv_add[:10]))
    if j.cv_top:
        _kv(pdf, t["top"], ", ".join(j.cv_top))
    _kv(pdf, t["source"], j.source.split(":")[0])
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*BLUE)
    pdf.cell(0, 6, clean(t["apply"] + ":"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "U", 8)
    pdf.multi_cell(0, 6, clean(j.url)[:180], link=j.url, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*INK)
    pdf.set_draw_color(*LIGHT)
    pdf.set_line_width(0.6)
    pdf.line(14, pdf.get_y() + 2, 196, pdf.get_y() + 2)
    pdf.set_line_width(0.2)
    pdf.ln(5)


def build(jobs: list[Job], cfg: dict, profile_langs: dict | None = None, lang: str = "en",
          when: datetime | None = None) -> bytes:
    t = T.get(lang, T["en"])
    when = when or datetime.now()
    pdf = _Doc(t)
    pdf.set_title(clean(t["title"].format(n=len(jobs))))
    pdf.set_author("job-radar")
    _cover(pdf, jobs, cfg, profile_langs or {}, when)
    pdf.add_page()
    for i, j in enumerate(jobs, 1):
        _card(pdf, i, j)
    return bytes(pdf.output())


def save(jobs: list[Job], cfg: dict, profile_langs: dict | None = None, lang: str = "en",
         when: datetime | None = None) -> Path:
    """Writes ofertas-YYYY-MM-DD-HHh.pdf (jobs-... in English) in `pdf_folder` and returns its path."""
    when = when or datetime.now()
    folder = Path(cfg.get("pdf_folder") or "reports").expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    stem = {"es": "ofertas", "pt": "vagas"}.get(lang, "jobs")
    path = folder / f"{stem}-{when:%Y-%m-%d-%Hh%M}.pdf"
    path.write_bytes(build(jobs, cfg, profile_langs, lang, when))
    return path
