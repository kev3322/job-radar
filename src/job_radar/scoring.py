"""Scores each job (0-100) against your profile.

The posting is searched for technologies from a known vocabulary (yours plus a common
market list). The score is:

  * 70 %: how much of what the posting asks for you cover (weighted by your level in each skill).
  * 30 %: whether the job title matches the roles you are looking for.

It also returns which skills match and which are missing: the keywords worth highlighting
in your CV (or learning) for that job.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .models import Job
from .text import contains_term, normalize

LEVEL_WEIGHT = {"strong": 1.0, "medium": 0.75, "basic": 0.4,
                "fuerte": 1.0, "medio": 0.75, "basico": 0.4}  # Spanish aliases

# Technologies common in postings that may not be in your profile.
# Each entry: display name -> aliases to look for.
MARKET_VOCAB: dict[str, list[str]] = {
    "Java": ["java"], "Spring": ["spring", "spring boot"], "Go": ["golang"],
    "C#": ["c#"], ".NET": [".net", "dotnet"], "PHP": ["php"], "Laravel": ["laravel"],
    "Ruby": ["ruby", "rails"], "TypeScript": ["typescript"], "Angular": ["angular"],
    "Vue": ["vue", "vue.js", "vuejs"], "Django": ["django"], "FastAPI": ["fastapi"],
    "Flask": ["flask"], "NestJS": ["nestjs", "nest.js"], "GraphQL": ["graphql"],
    "AWS": ["aws", "amazon web services"], "Azure": ["azure"], "GCP": ["gcp", "google cloud"],
    "Kubernetes": ["kubernetes", "k8s"], "Terraform": ["terraform"], "Docker": ["docker"],
    "PostgreSQL": ["postgresql", "postgres"], "MySQL": ["mysql"], "Redis": ["redis"],
    "Kafka": ["kafka"], "RabbitMQ": ["rabbitmq"], "Microservices": ["microservices", "microservicios"],
    "CI/CD": ["ci/cd", "jenkins", "github actions", "gitlab ci"], "Selenium": ["selenium"],
    "Cypress": ["cypress"], "Playwright": ["playwright"], "Jest": ["jest"], "Postman": ["postman"],
    "JMeter": ["jmeter"], "Burp Suite": ["burp suite", "burp"], "OWASP": ["owasp"],
    "SIEM": ["siem", "splunk", "qradar"], "Pentesting": ["pentesting", "pentest", "penetration testing"],
    "Linux": ["linux"], "Git": ["git"], "Scrum": ["scrum"], "Jira": ["jira"], "SQL": ["sql"],
    "MongoDB": ["mongodb", "mongo"], "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs", "node"], "Express": ["express", "express.js"],
    "Python": ["python"], "JavaScript": ["javascript"], "REST": ["api rest", "apis rest", "rest api", "rest apis", "restful", "api restful", "apis restful"],
}


@dataclass
class Skill:
    name: str
    aliases: list[str]
    level: str = "medium"

    @property
    def weight(self) -> float:
        return LEVEL_WEIGHT.get(self.level.lower(), 0.75)


@dataclass
class Profile:
    skills: list[Skill]
    target_roles: list[str] = field(default_factory=list)
    languages: dict[str, str] = field(default_factory=dict)  # {"es": "native", "en": "B2"}
    cv_text: str = ""        # your CV as text (cv_file), used for the ATS % of every job
    fields: list[str] = field(default_factory=list)  # career fields (fields.py); empty = tech

    @property
    def vocab(self) -> dict[str, list[str]]:
        from .fields import vocab_for  # lazy: fields imports this module
        return vocab_for(self.fields)

    @property
    def english_level(self) -> str | None:
        return self.languages.get("en")

    @classmethod
    def from_dict(cls, d: dict, base_dir: str | Path = ".") -> "Profile":
        from .fields import vocab_for
        fields = [str(f) for f in (d.get("fields") or [])]
        market = vocab_for(fields)
        skills: list[Skill] = []
        for s in d.get("skills", []):
            if isinstance(s, str):
                s = {"name": s}
            aliases = s.get("aliases") or market.get(s["name"]) or MARKET_VOCAB.get(s["name"], [s["name"]])
            skills.append(Skill(s["name"], list(aliases), s.get("level", "medium")))

        # cv_file: your CV (.md, .txt, .tex, .docx or .pdf). Gives every job an ATS % and picks up
        # known technologies from your CV that you did not list.
        cv_text = ""
        if d.get("cv_file"):
            cv = Path(base_dir, d["cv_file"])
            if cv.exists():
                from .tailor import read_cv  # lazy: tailor imports this module
                cv_text = read_cv(cv)
                text = normalize(cv_text)
                have = {s.name for s in skills}
                for name, aliases in market.items():
                    if name not in have and _found(text, aliases):
                        skills.append(Skill(name, aliases, d.get("cv_skill_level", "medium")))

        languages = {str(k).lower(): str(v) for k, v in (d.get("languages") or {}).items()}
        if d.get("english_level") and "en" not in languages:  # old format
            languages["en"] = d["english_level"]
        return cls(skills, d.get("target_roles", []), languages, cv_text, fields)


def _compact_roles(t: str) -> str:
    """'Back-end', 'back end' -> 'backend' (same for front end and full stack)."""
    return re.sub(r"\b(back|front|full)[- ](end|stack)\b", r"\1\2", t)


def _found(text_norm: str, aliases: list[str]) -> bool:
    return any(contains_term(text_norm, a) for a in aliases)


def score_job(job: Job, profile: Profile) -> Job:
    text_norm = normalize(f"{job.title}\n{job.description}")

    mine = {s.name: s for s in profile.skills}
    vocab = dict(profile.vocab)
    for s in profile.skills:
        vocab[s.name] = s.aliases  # your aliases win

    requested = [name for name, aliases in vocab.items() if _found(text_norm, aliases)]
    matched = [n for n in requested if n in mine]
    missing = [n for n in requested if n not in mine]

    if requested:
        covered = sum(mine[n].weight for n in matched)
        skill_part = covered / len(requested)
    else:
        skill_part = 0.0

    title_norm = _compact_roles(normalize(job.title))
    roles = [_compact_roles(normalize(r)) for r in profile.target_roles]
    role_part = 1.0 if any(contains_term(title_norm, r) for r in roles) else 0.0
    if not profile.target_roles:
        role_part = skill_part  # no roles defined: all weight goes to skills

    job.score = round(100 * (0.7 * skill_part + 0.3 * role_part))
    job.matched_skills = matched
    job.missing_skills = missing
    return job
