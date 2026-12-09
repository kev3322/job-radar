"""Tailors your CV to one job: ATS keyword match, what to highlight, and a tailored draft.

Works offline and for free. With an Anthropic API key it can also ask Claude to rewrite the
draft (XYZ / CAR bullets), under a strict rule: never add experience you do not have.

    report = ats_report(cv_text, job, profile)
    draft  = tailor_markdown(cv_markdown, job, report)          # deterministic
    draft  = llm_tailor(cv_markdown, job, report)               # optional, needs ANTHROPIC_API_KEY

Inspired by career-ops (github.com/career-ops-hq/career-ops); see docs/CV.md to use both together.
"""

from __future__ import annotations

import os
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
    tips: list[str] = field(default_factory=list)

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

    tips = []
    if add:
        tips.append(f"You know {', '.join(add[:5])} but your CV does not say so: add each one inside an "
                    "achievement where you used it, e.g. 'Cut X by Y% (result) by doing Z with "
                    f"{add[0]}' (XYZ).")
    if in_cv:
        tips.append(f"Move the bullets that mention {', '.join(in_cv[:4])} to the top of each role and "
                    "use the posting's exact wording.")
    if gaps:
        tips.append(f"Not in your profile: {', '.join(gaps[:5])}. Do not claim them; mention related "
                    "experience only if it is true, or treat them as what to learn next.")
    if job.title:
        tips.append(f"Put the job title ('{job.title}') or its closest true equivalent in your headline/summary.")
    return ATSReport(score, keywords, in_cv, add, gaps, tips)


# ---------------------------------------------------------------------------
# Deterministic tailored draft (Markdown CV in, Markdown CV out)
# ---------------------------------------------------------------------------

_BULLET = re.compile(r"^(\s*[-*+]\s+)(.*)$")


def _bold(line: str, words: list[str]) -> str:
    for w in sorted(words, key=len, reverse=True):
        line = re.sub(rf"(?<![\w*])({re.escape(w)})(?![\w*])", r"**\1**", line, count=1, flags=re.I)
    return line


def _relevance(line: str, terms: list[list[str]]) -> int:
    n = normalize(line)
    return sum(1 for aliases in terms if any(contains_term(n, a) for a in aliases))


def tailor_markdown(cv_md: str, job: Job, report: ATSReport, profile: Profile | None = None) -> str:
    """Reorders bullets inside each section by relevance to the job and bolds the job's keywords.
    Nothing is invented: every line comes from your CV."""
    vocab = _aliases(profile)
    terms = [vocab.get(k, [k]) for k in report.keywords]
    out: list[str] = []
    block: list[str] = []

    def flush():
        if block:
            ranked = sorted(enumerate(block), key=lambda p: (-_relevance(p[1], terms), p[0]))
            out.extend(_bold(line, report.in_cv) for _, line in ranked)
            block.clear()

    for line in cv_md.splitlines():
        if _BULLET.match(line):
            block.append(line)
        else:
            flush()
            out.append(line)
    flush()

    head = [f"<!-- Tailored by job-radar for: {job.title} @ {job.company} ({job.url}) -->",
            f"<!-- ATS keyword match before tailoring: {report.score}% -->", ""]
    notes = ["", "---", "", "<!-- Checklist (delete before sending) -->"]
    notes += [f"<!-- - {t} -->" for t in report.tips]
    return "\n".join(head + out + notes) + "\n"


# ---------------------------------------------------------------------------
# Optional: Claude rewrite
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You tailor CVs to one job posting. Hard rules:
- Never invent employers, titles, dates, degrees, numbers, tools or achievements. Use only facts in the CV.
- Rewrite bullets as achievements (XYZ: accomplished X, measured by Y, by doing Z; or CAR). Keep real numbers; do not create new ones. If a bullet has no metric, keep it qualitative.
- Use the posting's exact wording for skills the candidate really has (listed under IN_CV and ADD). Weave ADD skills into the bullet where the CV shows they were used; if the CV gives no such place, list them in Skills only.
- Never mention GAPS as skills.
- ATS-friendly Markdown: one column, plain headings (Summary, Experience, Education, Skills), no tables or emojis.
- Write in the same language as the job posting.
Return only the tailored CV in Markdown."""


def llm_tailor(cv_md: str, job: Job, report: ATSReport, model: str | None = None) -> str:
    """Rewrites the CV with Claude. Needs `pip install anthropic` and ANTHROPIC_API_KEY (or `ant auth login`)."""
    import anthropic  # optional dependency

    client = anthropic.Anthropic()
    user = (f"JOB: {job.title} at {job.company}\nURL: {job.url}\n\nPOSTING:\n{job.description[:12000]}\n\n"
            f"KEYWORDS: {', '.join(report.keywords)}\nIN_CV: {', '.join(report.in_cv)}\n"
            f"ADD: {', '.join(report.add)}\nGAPS: {', '.join(report.gaps)}\n\nCV:\n{cv_md}")
    response = client.beta.messages.create(
        model=model or os.environ.get("JOB_RADAR_LLM_MODEL", "claude-opus-5-5"),
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined this request; use the offline draft instead.")
    return "".join(b.text for b in response.content if b.type == "text").strip() + "\n"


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
