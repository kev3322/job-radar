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
           "apply": "Postular", "tailor": "Adaptar CV", "approx": "≈ {v} USD/mes", "match": "Match", "cv_short": "CV",
           "col_job": "Puesto", "col_company": "Empresa", "col_salary": "Sueldo (USD/mes)", "col_mode": "Modalidad",
           "footer": "Enviado por job-radar. Para pausar las alertas pon JOB_RADAR_ENABLED en false o paused: true en config.yaml.",
           "per": {"month": "/mes", "year": "/año", "hour": "/hora", "week": "/semana", "day": "/día"}},
    "en": {"header": "🔎 {n} jobs for you", "remote": "🌎 Remote", "hybrid": "🏢🏠 Hybrid",
           "onsite": "🏢 On-site", "unknown": "❔ Work mode not stated", "no_place": "no location",
           "no_salary": "💰 Salary not posted", "langs": "🗣 Languages", "no_langs": "none required",
           "have": "✅ You have", "missing": "📌 Missing / highlight", "open": "Open job",
           "cv": "📄 Your CV: {n}% of the keywords", "cv_add": "add",
           "apply": "Apply", "tailor": "Tailor CV", "approx": "≈ {v} USD/mo", "match": "Match", "cv_short": "CV",
           "col_job": "Job", "col_company": "Company", "col_salary": "Salary (USD/mo)", "col_mode": "Work mode",
           "footer": "Sent by job-radar. To pause alerts set JOB_RADAR_ENABLED to false or paused: true in config.yaml.",
           "per": {"month": "/mo", "year": "/yr", "hour": "/h", "week": "/wk", "day": "/day"}},
    "pt": {"header": "🔎 {n} vagas para você", "remote": "🌎 Remoto", "hybrid": "🏢🏠 Híbrido",
           "onsite": "🏢 Presencial", "unknown": "❔ Modalidade não informada", "no_place": "sem local",
           "no_salary": "💰 Salário não informado", "langs": "🗣 Idiomas", "no_langs": "nenhum exigido",
           "have": "✅ Você tem", "missing": "📌 Falta / destacar", "open": "Ver vaga",
           "cv": "📄 Seu CV: {n}% das palavras-chave", "cv_add": "adicione",
           "apply": "Candidatar", "tailor": "Adaptar CV", "approx": "≈ {v} USD/mês", "match": "Match", "cv_short": "CV",
           "col_job": "Vaga", "col_company": "Empresa", "col_salary": "Salário (USD/mês)", "col_mode": "Modalidade",
           "footer": "Enviado pelo job-radar. Para pausar os alertas defina JOB_RADAR_ENABLED como false ou paused: true no config.yaml.",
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
    """JSON representation (for webhooks such as n8n, Make or Zapier)."""
    return {
        "title": job.title, "company": job.company, "url": job.url, "source": job.source, "score": job.score,
        "modality": job.modality, "location": job.location, "countries": job.countries,
        "salary_min": job.salary_min, "salary_max": job.salary_max, "salary_currency": job.salary_currency,
        "salary_period": job.salary_period, "languages": job.languages,
        "matched_skills": job.matched_skills, "missing_skills": job.missing_skills,
        "keywords": job.keywords, "ats_score": job.ats_score, "cv_add": job.cv_add, "priority": job.priority,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
    }


def job_block(i: int, job: Job, lang: str = "en", fmt: str = "html") -> str:
    """One job as a compact card. fmt: html (Telegram) | md (Discord/Slack)."""
    t = _t(lang)
    e = html.escape if fmt == "html" else (lambda s, **_: s)
    b = (lambda x: f"<b>{x}</b>") if fmt == "html" else (lambda x: f"**{x}**")
    langs = ", ".join(f"{k.upper()} {v}" for k, v in job.languages.items()) or t["no_langs"]
    title = f'<a href="{e(job.url, quote=True)}">{e(job.title)}</a>' if fmt == "html" else job.title
    score = f"🎯 {b(f'{job.score}/100')}"
    if job.ats_score is not None:
        score += f" · 📄 {t['cv_short']} {job.ats_score}%"
    lines = [
        f"{b(f'{i}.')} {b(title) if fmt != 'html' else '<b>' + title + '</b>'}",
        f"🏷 {e(job.company or '?')} · {e(job.source)}",
        score,
        f"{t.get(job.modality, job.modality)} · 📍 {e(job.location or t['no_place'])}",
        salary_text(job, lang),
        f"{t['langs']}: {langs}",
    ]
    if job.matched_skills:
        lines.append(f"{t['have']}: {e(', '.join(job.matched_skills[:8]))}")
    if job.missing_skills:
        lines.append(f"{t['missing']}: {e(', '.join(job.missing_skills[:6]))}")
    if job.cv_add:
        lines.append(f"✍️ {t['cv_add'].capitalize()}: {e(', '.join(job.cv_add[:4]))}")
    if fmt != "html":
        lines.append(f"<{job.url}>")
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


def build_telegram(jobs: list[Job], head: str, lang: str = "en", max_len: int = 3900) -> list[tuple[str, dict]]:
    """Telegram messages, each with a keyboard of "Apply" URL buttons for the jobs it contains
    (URL buttons need no server: they just open the posting)."""
    t = _t(lang)
    out: list[tuple[str, list]] = []
    text, rows = f"<b>{html.escape(head)}</b>\n", []
    for i, job in enumerate(jobs, 1):
        block = "\n" + job_block(i, job, lang, "html") + "\n"
        if len(text) + len(block) > max_len:
            out.append((text, rows))
            text, rows = "", []
        text += block
        button = {"text": f"{i} · {t['apply']} ↗", "url": job.url}
        if rows and len(rows[-1]) < 2:
            rows[-1].append(button)
        else:
            rows.append([button])
    if text.strip():
        out.append((text, rows))
    return [(msg, {"inline_keyboard": kb}) for msg, kb in out]


def telegram_buttons(jobs: list[Job], lang: str = "en") -> list[dict]:
    return [kb for _, kb in build_telegram(jobs, "", lang)]


def build_email_html(jobs: list[Job], head: str, lang: str = "en", dashboard_url: str = "") -> str:
    """Email-safe HTML (tables + inline styles): a summary table, then one card per job."""
    t = _t(lang)
    e = html.escape
    mode = {"remote": t["remote"], "hybrid": t["hybrid"], "onsite": t["onsite"], "unknown": t["unknown"]}
    pill = lambda txt, bg, fg: (f'<span style="display:inline-block;padding:2px 8px;margin:2px 4px 2px 0;border-radius:99px;'
                               f'background:{bg};color:{fg};font-size:12px">{e(txt)}</span>')
    btn = lambda txt, url, primary: (f'<a href="{e(url, quote=True)}" style="display:inline-block;padding:8px 14px;margin-right:8px;'
                                    f'border-radius:8px;text-decoration:none;font-weight:600;font-size:13px;'
                                    + ("background:#2250d9;color:#ffffff" if primary else "background:#eef2ff;color:#2250d9")
                                    + f'">{e(txt)}</a>')

    rows = "".join(
        f'<tr><td style="padding:8px;border-bottom:1px solid #e2e8f0;color:#64748b">{i}</td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0"><a href="{e(j.url, quote=True)}" style="color:#0f172a;font-weight:600;text-decoration:none">{e(j.title)}</a></td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0;color:#475569">{e(j.company or "?")}</td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0;font-weight:700;color:{"#047857" if j.score >= 70 else "#2250d9" if j.score >= 45 else "#64748b"}">{j.score}</td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0">{"" if j.ats_score is None else f"{j.ats_score}%"}</td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0;white-space:nowrap">{e(usd_text(j) or "—")}</td>'
        f'<td style="padding:8px;border-bottom:1px solid #e2e8f0;white-space:nowrap">{e(mode.get(j.modality, j.modality))}</td></tr>'
        for i, j in enumerate(jobs, 1))
    th = lambda x: f'<th align="left" style="padding:8px;border-bottom:2px solid #cbd5e1;font-size:12px;color:#64748b;text-transform:uppercase">{e(x)}</th>'
    table = (f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border-collapse:collapse;font-size:13px;margin:8px 0 24px">'
             f'<tr>{th("#")}{th(t["col_job"])}{th(t["col_company"])}{th(t["match"])}{th(t["cv_short"])}{th(t["col_salary"])}{th(t["col_mode"])}</tr>{rows}</table>')

    cards = []
    for i, j in enumerate(jobs, 1):
        langs = ", ".join(f"{k.upper()} {v}" for k, v in j.languages.items()) or t["no_langs"]
        chips = (pill(mode.get(j.modality, j.modality), "#e7f7ef" if j.modality == "remote" else "#f1f5f9", "#047857" if j.modality == "remote" else "#475569")
                 + pill("📍 " + (j.location or t["no_place"]), "#f1f5f9", "#475569")
                 + pill(salary_text(j, lang), "#f1f5f9", "#0f172a")
                 + pill(f"{t['langs']}: {langs}", "#f1f5f9", "#475569"))
        skills = "".join(pill(x, "#e7f7ef", "#047857") for x in j.matched_skills[:8]) + "".join(pill(x, "#fff4e5", "#b45309") for x in j.missing_skills[:6])
        cv = (f'<div style="margin-top:8px;font-size:13px;color:#1d4ed8">{e(t["cv"].format(n=j.ats_score))}'
              + (f' · {e(t["cv_add"])}: {e(", ".join(j.cv_add[:4]))}' if j.cv_add else "") + "</div>") if j.ats_score is not None else ""
        buttons = btn(t["apply"] + " ↗", j.url, True) + (btn(t["tailor"], dashboard_url, False) if dashboard_url else "")
        cards.append(
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border:1px solid #e2e8f0;border-radius:12px;margin:0 0 12px;background:#ffffff">'
            f'<tr><td style="padding:16px">'
            f'<div style="font-size:12px;color:#64748b">#{i} · {e(j.source)}</div>'
            f'<div style="font-size:17px;font-weight:700;margin:2px 0"><a href="{e(j.url, quote=True)}" style="color:#0f172a;text-decoration:none">{e(j.title)}</a></div>'
            f'<div style="font-size:14px;color:#475569;margin-bottom:8px">{e(j.company or "?")} · '
            f'<b style="color:{"#047857" if j.score >= 70 else "#2250d9"}">{j.score}/100</b></div>'
            f'<div>{chips}</div><div style="margin-top:6px">{skills}</div>{cv}'
            f'<div style="margin-top:12px">{buttons}</div></td></tr></table>')

    return (f'<!DOCTYPE html><html><body style="margin:0;padding:0;background:#f4f6fa">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#f4f6fa"><tr><td align="center" style="padding:24px 12px">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:680px;font-family:Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#0f172a">'
            f'<tr><td style="padding:0 0 12px"><div style="font-size:13px;color:#2250d9;font-weight:700">job-radar</div>'
            f'<div style="font-size:22px;font-weight:700">{e(head)}</div></td></tr>'
            f'<tr><td style="background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;padding:8px 12px">{table}</td></tr>'
            f'<tr><td style="padding-top:16px">{"".join(cards)}</td></tr>'
            f'<tr><td style="padding:16px 0;font-size:12px;color:#64748b">{e(t["footer"])}</td></tr>'
            f'</table></td></tr></table></body></html>')
