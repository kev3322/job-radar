"""Running job-radar on your own computer, without GitHub: a PDF in your folder every N hours or at fixed times.

    python -m job_radar setup              # window (or --terminal): your CV, priorities, folder, schedule
    python -m job_radar schedule --every 10
    python -m job_radar schedule --at 08:00,18:00
    python -m job_radar unschedule

The scheduler (Task Scheduler on Windows, launchd on macOS, cron on Linux) wakes job-radar every hour;
job-radar only searches when N hours passed since the last search (data/last_run). So if the computer
was off or asleep, the search runs within the hour after it is back on: nothing is lost.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

TASK = "JobRadar"
PLIST = Path.home() / "Library" / "LaunchAgents" / "com.jobradar.plist"
CRON_TAG = "# job-radar"


# ------------------------------------------------------------------ .env
def load_env(path: str | Path = ".env") -> None:
    """KEY=VALUE lines into os.environ (values already set win). Comments and blank lines are skipped."""
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def save_env(values: dict[str, str], path: str | Path = ".env") -> None:
    """Adds or replaces keys in .env (kept only on this computer: .env is in .gitignore)."""
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else ["# job-radar private settings. Never share or commit this file."]
    keys = set(values)
    lines = [l for l in lines if l.partition("=")[0].strip() not in keys]
    lines += [f"{k}={v}" for k, v in values.items()]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        p.chmod(0o600)
    except OSError:
        pass


# ------------------------------------------------------------- is it time?
def due(every_hours: float, stamp: str | Path = "data/last_run", now: float | None = None) -> bool:
    """True when `every_hours` passed since the last search (10 minutes of margin)."""
    now = time.time() if now is None else now
    try:
        last = float(Path(stamp).read_text().strip())
    except (OSError, ValueError):
        return True
    return now - last >= every_hours * 3600 - 600


def due_at(times: list[str], stamp: str | Path = "data/last_run", now: float | None = None) -> bool:
    """Fixed times ("08:00", "18:30"), local clock: True when the latest of those times that already
    passed (today or yesterday) came after the last search. A computer that was off at 08:00 searches
    as soon as it is back on."""
    from datetime import datetime, timedelta
    now_dt = datetime.fromtimestamp(time.time() if now is None else now)
    slots = []
    for t in times:
        h, _, m = str(t).strip().partition(":")
        for back in (0, 1):
            day = now_dt - timedelta(days=back)
            slots.append(day.replace(hour=int(h), minute=int(m or 0), second=0, microsecond=0))
    past = [s for s in slots if s <= now_dt]
    if not past:
        return False
    try:
        last = datetime.fromtimestamp(float(Path(stamp).read_text().strip()))
    except (OSError, ValueError):
        return True
    return last < max(past)


def parse_times(text: str) -> list[str]:
    """ "8, 18:30" -> ["08:00", "18:30"]; raises ValueError on a bad time."""
    out = []
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        h, _, m = part.partition(":")
        h, m = int(h), int(m or 0)
        if not (0 <= h < 24 and 0 <= m < 60):
            raise ValueError(part)
        out.append(f"{h:02d}:{m:02d}")
    if not out:
        raise ValueError(text)
    return sorted(set(out))


def mark_run(stamp: str | Path = "data/last_run", now: float | None = None) -> None:
    p = Path(stamp)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(str(int(time.time() if now is None else now)))


# --------------------------------------------------------------- scheduler
def command(home: Path, every: float | None = None, at: list[str] | None = None) -> list[str]:
    """What the scheduler runs: this Python, in this folder, every hour; job-radar decides if it is time
    (`--every N` hours since the last search, or `--at 08:00,18:00`)."""
    exe = Path(sys.executable)
    if platform.system() == "Windows" and (exe.parent / "pythonw.exe").exists():
        exe = exe.parent / "pythonw.exe"  # no console window popping up every hour
    when = ["--at", ",".join(at)] if at else ["--every", f"{every or 10:g}"]
    return [str(exe), "-m", "job_radar", "--home", str(home), *when, "--log", "data/radar.log"]


def describe(every: float | None = None, at: list[str] | None = None) -> str:
    return f"searches at {', '.join(at)}" if at else f"searches every {every or 10:g} h"


def _quote_win(args: list[str]) -> str:
    return " ".join(f'"{a}"' if " " in a or not a else a for a in args)


def schedule(every: float | None = None, home: str | Path = ".", dry_run: bool = False,
             at: list[str] | None = None) -> str:
    """Installs (or replaces) the hourly task. Returns a short description of what was done."""
    home = Path(home).resolve()
    cmd = command(home, every, at)
    how = describe(every, at)
    system = platform.system()
    if system == "Windows":
        run = ["schtasks", "/Create", "/F", "/TN", TASK, "/SC", "HOURLY", "/TR", _quote_win(cmd)]
        what = f"Windows Task Scheduler: task '{TASK}', every hour ({how})"
    elif system == "Darwin":
        args = "".join(f"<string>{a}</string>" for a in cmd)
        plist = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
                 f'"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>'
                 f"<key>Label</key><string>com.jobradar</string><key>ProgramArguments</key><array>{args}</array>"
                 f"<key>StartInterval</key><integer>3600</integer><key>RunAtLoad</key><true/>"
                 f"<key>WorkingDirectory</key><string>{home}</string></dict></plist>\n")
        if not dry_run:
            PLIST.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["launchctl", "unload", str(PLIST)], capture_output=True)
            PLIST.write_text(plist, encoding="utf-8")
        run = ["launchctl", "load", str(PLIST)]
        what = f"macOS launchd: {PLIST}, every hour ({how})"
    else:
        line = "17 * * * * " + " ".join(f"'{a}'" for a in cmd) + f" {CRON_TAG}"
        if dry_run:
            return f"cron: {line}"
        if not shutil.which("crontab"):
            raise RuntimeError("crontab not found: install cron, or run `python -m job_radar --every 10` from any scheduler")
        current = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        kept = [l for l in current.splitlines() if CRON_TAG not in l]
        subprocess.run(["crontab", "-"], input="\n".join(kept + [line]) + "\n", text=True, check=True)
        return f"cron: every hour at minute 17 ({how})"
    if not dry_run:
        subprocess.run(run, check=True, capture_output=True)
    return what


def unschedule() -> str:
    system = platform.system()
    if system == "Windows":
        subprocess.run(["schtasks", "/Delete", "/F", "/TN", TASK], capture_output=True)
        return f"Removed the Windows task '{TASK}'."
    if system == "Darwin":
        subprocess.run(["launchctl", "unload", str(PLIST)], capture_output=True)
        PLIST.unlink(missing_ok=True)
        return "Removed the launchd job."
    current = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    kept = [l for l in current.splitlines() if CRON_TAG not in l]
    subprocess.run(["crontab", "-"], input="\n".join(kept) + "\n", text=True)
    return "Removed the cron line."
