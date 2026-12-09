"""Remembers which jobs were already sent (a plain JSON file, easy to keep in Git)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


class SeenStore:
    def __init__(self, path: str | Path, keep_days: int = 45):
        self.path = Path(path)
        self.keep_days = keep_days
        self.seen: dict[str, str] = {}
        if self.path.exists():
            self.seen = json.loads(self.path.read_text(encoding="utf-8") or "{}")

    def __contains__(self, key: str) -> bool:
        return key in self.seen

    def add(self, key: str) -> None:
        self.seen[key] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    def save(self) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=self.keep_days)
        self.seen = {k: v for k, v in self.seen.items() if datetime.fromisoformat(v) >= cutoff}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.seen, indent=1, sort_keys=True), encoding="utf-8")
