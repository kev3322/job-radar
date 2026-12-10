"""Texts shared by the PDF and the terminal preview: salaries in USD, one job as text or JSON."""

from __future__ import annotations

from .models import Job

# Digest texts. `ui_language` in config.yaml: en | es | pt
I18N = {
    "es": {"header": "🔎 {n} ofertas para ti", "remote": "🌎 Remoto", "hybrid": "🏢🏠 Híbrido",
           "onsite": "🏢 Presencial", "unknown": "❔ Modalidad no indicada", "no_place": "sin ubicación",
           "no_salary": "💰 Sueldo no publicado", "langs": "🗣 Idiomas", "no_langs": "no pide otro idioma",
           "have": "✅ Tienes", "missing": "📌 Te falta / resaltar",
           "cv_add": "agrega",
           "approx": "≈ {v} USD/mes", "cv_short": "CV",
           "per": {"month": "/mes", "year": "/año", "hour": "/hora", "week": "/semana", "day": "/día"}},
    "en": {"header": "🔎 {n} jobs for you", "remote": "🌎 Remote", "hybrid": "🏢🏠 Hybrid",
           "onsite": "🏢 On-site", "unknown": "❔ Work mode not stated", "no_place": "no location",
           "no_salary": "💰 Salary not posted", "langs": "🗣 Languages", "no_langs": "none required",
           "have": "✅ You have", "missing": "📌 Missing / highlight",
           "cv_add": "add",
           "approx": "≈ {v} USD/mo", "cv_short": "CV",
           "per": {"month": "/mo", "year": "/yr", "hour": "/h", "week": "/wk", "day": "/day"}},
    "pt": {"header": "🔎 {n} vagas para você", "remote": "🌎 Remoto", "hybrid": "🏢🏠 Híbrido",
           "onsite": "🏢 Presencial", "unknown": "❔ Modalidade não informada", "no_place": "sem local",
           "no_salary": "💰 Salário não informado", "langs": "🗣 Idiomas", "no_langs": "nenhum exigido",
           "have": "✅ Você tem", "missing": "📌 Falta / destacar",
           "cv_add": "adicione",
           "approx": "≈ {v} USD/mês", "cv_short": "CV",
           "per": {"month": "/mês", "year": "/ano", "hour": "/hora", "week": "/semana", "day": "/dia"}},
}


def _t(lang: str) -> dict:
    return I18N.get(lang, I18N["en"])


def header(n: int, lang: str = "en", when: str = "") -> str:
    return f"{_t(lang)['header'].format(n=n)}{' · ' + when if when else ''}"


def salary_text(job: Job, lang: str = "en") -> str:
    t = _t(lang)
    if not (job.salary_min or job.salary_max):
        return t["no_salary"]
    lo, hi = job.salary_min, job.salary_max
    rng = f"{lo:,.0f} - {hi:,.0f}" if lo and hi and lo != hi else f"{(hi or lo):,.0f}"
    text = f"💰 {rng} {job.salary_currency or ''}{t['per'].get(job.salary_period or '', '')}".strip()
    usd = usd_text(job)
    if usd and (job.salary_currency or "").upper() != "USD" or (usd and job.salary_period not in (None, "month")):
        text += f" ({t['approx'].format(v=usd)})"
    return text


def usd_text(job: Job) -> str:
    """'1,500 - 2,200' in USD per month, or '' when unknown."""
    lo, hi = job.usd_month or (None, None)
    if not (lo or hi):
        return ""
    return f"{lo:,.0f} - {hi:,.0f}" if lo and hi and round(lo) != round(hi) else f"{(hi or lo):,.0f}"


def job_dict(job: Job) -> dict:
    """JSON representation (`job-radar --json`, `job-radar tailor`)."""
    return {
        "title": job.title, "company": job.company, "url": job.url, "source": job.source, "score": job.score,
        "modality": job.modality, "location": job.location, "countries": job.countries,
        "salary_min": job.salary_min, "salary_max": job.salary_max, "salary_currency": job.salary_currency,
        "salary_period": job.salary_period, "languages": job.languages,
        "matched_skills": job.matched_skills, "missing_skills": job.missing_skills,
        "keywords": job.keywords, "ats_score": job.ats_score, "cv_add": job.cv_add, "priority": job.priority,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
    }


def job_block(i: int, job: Job, lang: str = "en") -> str:
    """One job as a plain-text card (terminal preview with --dry-run)."""
    t = _t(lang)
    langs = ", ".join(f"{k.upper()} {v}" for k, v in job.languages.items()) or t["no_langs"]
    score = f"🎯 {job.score}/100"
    if job.ats_score is not None:
        score += f" · 📄 {t['cv_short']} {job.ats_score}%"
    if job.priority:
        score += f" · ⭐ {job.priority}"
    lines = [
        f"{i}. {job.title}",
        f"🏷 {job.company or '?'} · {job.source}",
        score,
        f"{t.get(job.modality, job.modality)} · 📍 {job.location or t['no_place']}",
        salary_text(job, lang),
        f"{t['langs']}: {langs}",
    ]
    if job.matched_skills:
        lines.append(f"{t['have']}: {', '.join(job.matched_skills[:8])}")
    if job.missing_skills:
        lines.append(f"{t['missing']}: {', '.join(job.missing_skills[:6])}")
    if job.cv_add:
        lines.append(f"✍️ {t['cv_add'].capitalize()}: {', '.join(job.cv_add[:4])}")
    lines.append(job.url)
    return "\n".join(lines)


def preview(jobs: list[Job], head: str, lang: str = "en") -> str:
    """The whole list as text, for `job-radar --dry-run`."""
    return head + "\n\n" + "\n\n".join(job_block(i, j, lang) for i, j in enumerate(jobs, 1))
