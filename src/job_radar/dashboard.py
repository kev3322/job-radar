"""Writes the jobs shown by the web dashboard (web/).

The file keeps every job that passed your filters during the last `keep_days`, so the
dashboard has a history to work with, not just the latest digest. Application status lives in
the dashboard itself (your browser), never in this file.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import digest, tailor
from .models import Job


def update(path: str | Path, jobs: list[Job], keep_days: int = 30, max_jobs: int = 500, profile=None) -> int:
    path = Path(path)
    now = datetime.now(timezone.utc)
    old: dict[str, dict] = {}
    if path.exists():
        try:
            old = {j["key"]: j for j in json.loads(path.read_text(encoding="utf-8")).get("jobs", [])}
        except (ValueError, KeyError, TypeError):
            old = {}

    for job in jobs:
        entry = digest.job_dict(job)
        entry["key"] = job.key
        entry["first_seen"] = old.get(job.key, {}).get("first_seen") or now.isoformat(timespec="seconds")
        entry["last_seen"] = now.isoformat(timespec="seconds")
        old[job.key] = entry

    cutoff = now - timedelta(days=keep_days)
    kept = [j for j in old.values() if datetime.fromisoformat(j["last_seen"]) >= cutoff]
    kept.sort(key=lambda j: (j.get("score", 0), j["first_seen"]), reverse=True)
    kept = kept[:max_jobs]

    # Aliases of every keyword shown, so the dashboard can check them against your CV in the browser
    vocab_all = tailor._aliases(profile)
    used = {k for j in kept for k in (j.get("keywords") or [])}
    vocab = {k: vocab_all.get(k, [k]) for k in sorted(used)}

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"updated_at": now.isoformat(timespec="seconds"), "vocab": vocab, "jobs": kept},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    return len(kept)
