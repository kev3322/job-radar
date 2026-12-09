"""Builds the digest sent to Telegram, email, Discord/Slack or a webhook (n8n...)."""

from __future__ import annotations

import html

from .models import Job

# Digest texts. `ui_language` in config.yaml: en | es | pt
I18N = {
    "es": {"header": "🔎 {n} ofertas para ti", "remote": "🌎 Remoto", "hybrid": "🏢🏠 Híbrido",
           "onsite": "🏢 Presencial", "unknown": "❔ Modalidad no indicada", "no_place": "sin ubicación",
           "no_salary": "💰 Sueldo no publicado", "langs": "🗣 Idiomas", "no_langs": "no pide otro idioma",
           "have": "✅ Tienes", "missing": "📌 Te falta / resaltar", "open": "Ver oferta",
           "cv": "📄 Tu CV: {n}% de las palabras clave", "cv_add": "agrega",
           "per": {"month": "/mes", "year": "/año", "hour": "/hora", "week": "/semana", "day": "/día"}},
    "en": {"header": "🔎 {n} jobs for you", "remote": "🌎 Remote", "hybrid": "🏢🏠 Hybrid",
           "onsite": "🏢 On-site", "unknown": "❔ Work mode not stated", "no_place": "no location",
           "no_salary": "💰 Salary not posted", "langs": "🗣 Languages", "no_langs": "none required",
           "have": "✅ You have", "missing": "📌 Missing / highlight", "open": "Open job",
           "cv": "📄 Your CV: {n}% of the keywords", "cv_add": "add",
           "per": {"month": "/mo", "year": "/yr", "hour": "/h", "week": "/wk", "day": "/day"}},
    "pt": {"header": "🔎 {n} vagas para você", "remote": "🌎 Remoto", "hybrid": "🏢🏠 Híbrido",
           "onsite": "🏢 Presencial", "unknown": "❔ Modalidade não informada", "no_place": "sem local",
           "no_salary": "💰 Salário não informado", "langs": "🗣 Idiomas", "no_langs": "nenhum exigido",
           "have": "✅ Você tem", "missing": "📌 Falta / destacar", "open": "Ver vaga",
           "cv": "📄 Seu CV: {n}% das palavras-chave", "cv_add": "adicione",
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
    return f"💰 {rng} {job.salary_currency or ''}{t['per'].get(job.salary_period or '', '')}".strip()


def job_dict(job: Job) -> dict:
    """JSON representation (for webhooks such as n8n, Make or Zapier)."""
    return {
        "title": job.title, "company": job.company, "url": job.url, "source": job.source, "score": job.score,
        "modality": job.modality, "location": job.location, "countries": job.countries,
        "salary_min": job.salary_min, "salary_max": job.salary_max, "salary_currency": job.salary_currency,
        "salary_period": job.salary_period, "languages": job.languages,
        "matched_skills": job.matched_skills, "missing_skills": job.missing_skills,
        "keywords": job.keywords, "ats_score": job.ats_score, "cv_add": job.cv_add,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
    }


def job_block(i: int, job: Job, lang: str = "en", fmt: str = "html") -> str:
    """fmt: html (Telegram/email) | md (Discord/Slack)."""
    t = _t(lang)
    e = html.escape if fmt == "html" else (lambda s, **_: s)
    langs = ", ".join(f"{k.upper()} {v}" for k, v in job.languages.items()) or t["no_langs"]
    title = f"<b>{i}. {e(job.title)}</b>" if fmt == "html" else f"**{i}. {job.title}**"
    lines = [
        f"{title} · {job.score}/100",
        f"🏷 {e(job.company or '?')} · {e(job.source)}",
        f"{t.get(job.modality, job.modality)} · 📍 {e(job.location or t['no_place'])}",
        salary_text(job, lang),
        f"{t['langs']}: {langs}",
    ]
    if job.matched_skills:
        lines.append(f"{t['have']}: {e(', '.join(job.matched_skills[:8]))}")
    if job.missing_skills:
        lines.append(f"{t['missing']}: {e(', '.join(job.missing_skills[:6]))}")
    if job.ats_score is not None:
        cv = t["cv"].format(n=job.ats_score)
        if job.cv_add:
            cv += f" · {t['cv_add']}: {e(', '.join(job.cv_add[:4]))}"
        lines.append(cv)
    lines.append(f'<a href="{e(job.url, quote=True)}">{t["open"]}</a>' if fmt == "html" else f"<{job.url}>")
    return "\n".join(lines)


def build_messages(jobs: list[Job], head: str, lang: str = "en", fmt: str = "html", max_len: int = 3900) -> list[str]:
    """Splits into messages under the channel limit (Telegram 4096, Discord 2000)."""
    first = f"<b>{html.escape(head)}</b>\n" if fmt == "html" else f"**{head}**\n"
    messages, current = [], first
    for i, job in enumerate(jobs, 1):
        block = "\n" + job_block(i, job, lang, fmt) + "\n"
        if len(current) + len(block) > max_len:
            messages.append(current)
            current = ""
        current += block
    if current.strip():
        messages.append(current)
    return messages


def build_html_messages(jobs: list[Job], head: str, lang: str = "en", max_len: int = 3900) -> list[str]:
    return build_messages(jobs, head, lang, "html", max_len)


def build_email_html(jobs: list[Job], head: str, lang: str = "en") -> str:
    items = "".join(
        "<p style='margin:0 0 16px'>" + job_block(i, j, lang).replace("\n", "<br>") + "</p>"
        for i, j in enumerate(jobs, 1)
    )
    return f"<h2>{html.escape(head)}</h2>{items}"
