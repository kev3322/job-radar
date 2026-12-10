"""Suggestions to adapt your CV to one job: ATS keyword match, what to add, what to move up, what you lack.

job-radar never writes your CV for you: everyone keeps their own format. It tells you what to change and
why; for a full tailored CV (PDF) use career-ops (github.com/career-ops-hq/career-ops), see docs/CV.md.

    report = ats_report(cv_text, job, profile)
    text   = suggestions(cv_text, job, report, profile, lang="es")   # Markdown, works offline

Nothing is invented: "add" only lists skills from your own profile, and gaps are marked as gaps.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass, field

from .models import Job
from .scoring import Profile
from .text import contains_term, normalize

# Non-technology phrases that ATS filters and recruiters often search for.
PRACTICE_VOCAB: dict[str, list[str]] = {
    "API testing": ["api testing", "pruebas de api", "testing de api"],
    "Test automation": ["test automation", "automated testing", "automatizacion de pruebas", "pruebas automatizadas"],
    "Manual testing": ["manual testing", "pruebas manuales"],
    "Regression testing": ["regression", "regresion"],
    "Test cases": ["test cases", "casos de prueba"],
    "Unit testing": ["unit test", "unit testing", "pruebas unitarias"],
    "Performance testing": ["performance testing", "load testing", "pruebas de carga"],
    "Agile": ["agile", "agil"], "Kanban": ["kanban"],
    "Code review": ["code review", "revision de codigo"],
    "Debugging": ["debugging", "troubleshooting", "depuracion"],
    "Incident response": ["incident response", "respuesta a incidentes"],
    "Vulnerability assessment": ["vulnerability", "vulnerabilidad"],
    "Cloud": ["cloud", "nube"], "DevOps": ["devops"], "Observability": ["observability", "monitoring", "monitoreo"],
    "Documentation": ["documentation", "documentacion"],
    "Communication": ["communication skills", "comunicacion"],
    "Teamwork": ["teamwork", "trabajo en equipo"],
    "Problem solving": ["problem solving", "resolucion de problemas"],
    "Mentoring": ["mentoring", "mentoria"],
}


@dataclass
class ATSReport:
    score: int                                          # % of the job's keywords that your CV mentions
    keywords: list[str] = field(default_factory=list)   # what the employer asks for, most important first
    in_cv: list[str] = field(default_factory=list)      # already in your CV: keep them visible
    add: list[str] = field(default_factory=list)        # in your profile but not in your CV: add them where you used them
    gaps: list[str] = field(default_factory=list)       # neither: do NOT claim them; learn them or skip the job

    def to_dict(self) -> dict:
        return asdict(self)


def _aliases(profile: Profile | None) -> dict[str, list[str]]:
    from .fields import vocab_for
    fields = profile.fields if profile else []
    vocab = {**vocab_for(fields), **(PRACTICE_VOCAB if not fields or "tech" in fields else {})}
    for s in (profile.skills if profile else []):
        vocab[s.name] = s.aliases
    return vocab


def _count(text_norm: str, aliases: list[str]) -> int:
    total = 0
    for a in aliases:
        t = re.escape(normalize(a))
        total += len(re.findall(rf"(?<![a-z0-9]){t}(?![a-z0-9])", text_norm))
    return total


def job_keywords(job: Job, profile: Profile | None = None, limit: int = 25) -> list[str]:
    """Keywords the posting asks for, ranked: in the title first, then by how often they appear."""
    title = normalize(job.title)
    body = normalize(job.description)
    ranks: Counter[str] = Counter()
    for name, aliases in _aliases(profile).items():
        n = _count(body, aliases)
        in_title = any(contains_term(title, a) for a in aliases)
        if n or in_title:
            ranks[name] = n + (5 if in_title else 0)
    if not ranks:  # no description: fall back to what scoring found
        return list(dict.fromkeys(job.matched_skills + job.missing_skills))[:limit]
    return [k for k, _ in ranks.most_common(limit)]


def ats_report(cv_text: str, job: Job, profile: Profile | None = None) -> ATSReport:
    cv_norm = normalize(cv_text)
    vocab = _aliases(profile)
    mine = {s.name for s in (profile.skills if profile else [])}
    keywords = job_keywords(job, profile)

    in_cv = [k for k in keywords if any(contains_term(cv_norm, a) for a in vocab.get(k, [k]))]
    add = [k for k in keywords if k not in in_cv and k in mine]
    gaps = [k for k in keywords if k not in in_cv and k not in mine]
    score = round(100 * len(in_cv) / len(keywords)) if keywords else 0

    return ATSReport(score, keywords, in_cv, add, gaps)


# ---------------------------------------------------------------------------
# Suggestions (Markdown): what to add, what to move up, what you lack
# ---------------------------------------------------------------------------

S_TEXT = {
    "es": {"title": "Sugerencias para tu CV", "score": "Tu CV ya menciona el {n}% de las palabras clave de esta oferta.",
           "add": "Agrega (solo si es verdad)",
           "add_why": "Está en tu perfil pero tu CV no lo dice. Ponlo dentro de un logro donde lo usaste.",
           "up": "Mueve más arriba", "up_why": "Ya está en tu CV; súbelo a los primeros puntos y usa las mismas palabras de la oferta.",
           "at": "Hoy aparece en", "gaps": "No lo tienes",
           "gaps_why": "No lo inventes. Si tienes algo parecido y es verdad, menciónalo; si no, es lo que podrías aprender.",
           "headline": "Titular", "headline_tip": "Pon «{t}» (o lo más cercano que sea verdad) en tu titular o resumen.",
           "none": "Nada que agregar: tu CV ya cubre lo que pide.", "kw": "Palabras clave de la oferta, en orden"},
    "en": {"title": "Suggestions for your CV", "score": "Your CV already mentions {n}% of this job's keywords.",
           "add": "Add (only if true)",
           "add_why": "It is in your profile but your CV does not say it. Put it inside an achievement where you used it.",
           "up": "Move up", "up_why": "Already in your CV; move it to the first bullets and use the posting's exact words.",
           "at": "Now it appears in", "gaps": "You don't have it",
           "gaps_why": "Don't invent it. If you have something similar and true, mention that; otherwise it's what to learn next.",
           "headline": "Headline", "headline_tip": "Put “{t}” (or the closest true equivalent) in your headline or summary.",
           "none": "Nothing to add: your CV already covers what it asks.", "kw": "The posting's keywords, in order"},
    "pt": {"title": "Sugestões para o seu CV", "score": "Seu CV já menciona {n}% das palavras-chave desta vaga.",
           "add": "Adicione (só se for verdade)",
           "add_why": "Está no seu perfil mas o CV não diz. Coloque dentro de uma conquista em que você usou.",
           "up": "Suba no CV", "up_why": "Já está no seu CV; leve para os primeiros tópicos e use as mesmas palavras da vaga.",
           "at": "Hoje aparece em", "gaps": "Você não tem",
           "gaps_why": "Não invente. Se tiver algo parecido e verdadeiro, mencione; senão, é o que aprender.",
           "headline": "Título", "headline_tip": "Coloque «{t}» (ou o mais próximo que seja verdade) no título ou resumo.",
           "none": "Nada a adicionar: seu CV já cobre o que pede.", "kw": "Palavras-chave da vaga, em ordem"},
}


def _where(cv_text: str, aliases: list[str]) -> str | None:
    """First CV line that mentions the keyword (shortened), to show where it is now."""
    for line in cv_text.splitlines():
        if any(contains_term(normalize(line), a) for a in aliases):
            line = re.sub(r"^\s*[-*+#]+\s*", "", line).strip()
            return line if len(line) <= 90 else line[:87] + "..."
    return None


def suggestions(cv_text: str, job: Job, report: ATSReport, profile: Profile | None = None, lang: str = "en") -> str:
    """Markdown checklist of what to change in your CV for this job. Your CV file is not touched."""
    t = S_TEXT.get(lang, S_TEXT["en"])
    vocab = _aliases(profile)
    out = [f"# {t['title']}: {job.title}" + (f" · {job.company}" if job.company else ""), ""]
    if job.url:
        out += [job.url, ""]
    out += [t["score"].format(n=report.score), ""]
    if report.add:
        out += [f"## {t['add']}", "", f"_{t['add_why']}_", ""] + [f"- [ ] {k}" for k in report.add] + [""]
    if report.in_cv:
        out += [f"## {t['up']}", "", f"_{t['up_why']}_", ""]
        for k in report.in_cv[:6]:
            where = _where(cv_text, vocab.get(k, [k]))
            out.append(f"- [ ] {k}" + (f" · {t['at']}: \"{where}\"" if where else ""))
        out.append("")
    if report.gaps:
        out += [f"## {t['gaps']}", "", f"_{t['gaps_why']}_", ""] + [f"- {k}" for k in report.gaps] + [""]
    if not report.add and not report.gaps:
        out += [t["none"], ""]
    if job.title:
        out += [f"## {t['headline']}", "", "- [ ] " + t["headline_tip"].format(t=job.title), ""]
    if report.keywords:
        out += [f"<sub>{t['kw']}: {', '.join(report.keywords)}</sub>", ""]
    return "\n".join(out)


MAX_CV_BYTES = 10 * 1024 * 1024
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_cv(path) -> str:
    """CV as text from .md/.txt/.tex, .docx (stdlib only) or .pdf (needs `pip install pypdf`).
    The type is checked by the file's first bytes, not by its name."""
    from pathlib import Path
    p = Path(path)
    if p.stat().st_size > MAX_CV_BYTES:
        raise ValueError(f"{p.name} is larger than 10 MB")
    head = p.open("rb").read(8)
    if head.startswith(b"%PDF-"):
        try:
            from pypdf import PdfReader
        except ImportError as e:
            raise RuntimeError("reading PDF needs: pip install pypdf") from e
        text = "\n".join((page.extract_text() or "") for page in PdfReader(str(p)).pages[:15])
    elif head.startswith(b"PK\x03\x04"):
        import zipfile
        import xml.etree.ElementTree as ET
        with zipfile.ZipFile(p) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > 20 * MAX_CV_BYTES:  # zip bomb guard
                raise ValueError("document.xml is too large")
            root = ET.fromstring(z.read(info))
        lines = []
        for para in root.iter(_W + "p"):
            txt = "".join(t.text or "" for t in para.iter(_W + "t")).strip()
            if not txt:
                continue
            style = para.find(f"{_W}pPr/{_W}pStyle")
            style = (style.get(_W + "val") or "") if style is not None else ""
            is_list = para.find(f"{_W}pPr/{_W}numPr") is not None or style.lower().startswith("list")
            if style.lower().startswith(("heading", "title")):
                lines += ["", "## " + txt]
            else:
                lines.append(("- " if is_list else "") + txt)
        text = "\n".join(lines)
    elif b"\x00" in p.open("rb").read(4096):
        raise ValueError(f"{p.name}: unsupported file type (use .pdf, .docx, .md, .txt or .tex)")
    else:
        text = p.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"(?m)^\s*[•●◦▪■►–·]\s*", "- ", text)
    return text.strip() + "\n"


def career_ops_pipeline_lines(jobs: list[Job]) -> list[str]:
    """Lines for career-ops' URL inbox (data/pipeline.md), one job per line."""
    return [f"- [ ] {j.url} | {j.company} | {j.title}" for j in jobs if j.url]
