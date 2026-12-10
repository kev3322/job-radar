"""Common job model, whatever the source."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Job:
    source: str                      # "getonbrd", "linkedin", "freehire"...
    id: str                          # unique id within the source
    title: str
    company: str
    url: str
    description: str = ""            # plain text (no HTML)
    location: str = ""               # free text: "Bogotá, Colombia", "Remote"...
    countries: list[str] = field(default_factory=list)
    modality: str = "unknown"        # remote | hybrid | onsite | unknown
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: str | None = None  # "month" | "year" | "hour"...
    posted_at: datetime | None = None
    lang: str | None = None          # language of the posting, when the source says

    # Filled in by the analysis
    languages: dict[str, str] = field(default_factory=dict)  # required languages: {"en": "B2"}
    score: int = 0                    # 0-100
    priority: int = 0                 # 0-100: fits your preferences (priorities in config.yaml); orders, never hides
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)  # what the posting asks for, ranked (CV tailoring)
    ats_score: int | None = None      # % of those keywords your CV mentions (needs cv_file)
    cv_add: list[str] = field(default_factory=list)    # skills you have that your CV does not mention
    cv_top: list[str] = field(default_factory=list)    # already in your CV: move them up for this job
    usd_month: tuple[float | None, float | None] | None = None  # salary converted to USD per month (for messages)

    @property
    def key(self) -> str:
        """Stable key so a job is never sent twice."""
        return f"{self.source}:{self.id}"

    @property
    def same_key(self) -> str | None:
        """Title + company, so the same job found on another board next time is not sent again."""
        from .text import normalize
        if not self.company.strip():
            return None
        return "tc:" + " ".join(normalize(self.title).split()) + "|" + " ".join(normalize(self.company).split())

    @property
    def english_level(self) -> str | None:
        return self.languages.get("en")

    def monthly_salary_usd(self, fx_to_usd: dict[str, float] | None = None) -> tuple[float | None, float | None]:
        """Monthly salary in USD (converted with `fx_to_usd` for other currencies), or (None, None)."""
        cur = (self.salary_currency or "").upper()
        rate = 1.0 if cur == "USD" else (fx_to_usd or {}).get(cur)
        if not rate:
            return None, None
        factor = {"month": 1, "year": 1 / 12, "week": 52 / 12, "day": 21.67, "hour": 173.3}.get(
            self.salary_period or "month"
        )
        if factor is None:
            return None, None
        lo = self.salary_min * factor * rate if self.salary_min else None
        hi = self.salary_max * factor * rate if self.salary_max else None
        return lo, hi
