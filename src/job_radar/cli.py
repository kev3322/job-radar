"""Command line.

    python -m job_radar setup                    # the assistant: CV, preferences, PDF folder, schedule
    python -m job_radar                          # search now and write the PDF
    python -m job_radar --dry-run                # search and print, write nothing
    python -m job_radar tailor --cv cv.md --top 5   # tailor your CV (see docs/CV.md)
    python -m job_radar schedule --every 10 | --at 08:00,18:00   /   unschedule
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import digest, pipeline
from .scoring import Profile
from .store import SeenStore


def load_yaml(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def paused(cfg: dict, today=None) -> str:
    """Why notifications are paused, or "" if they are not. Pause when you get hired:
    `paused: true`, `pause_until: 2027-03-01` in config.yaml, or the JOB_RADAR_PAUSED=true env var."""
    from datetime import date
    if str(os.environ.get("JOB_RADAR_PAUSED", "")).lower() in ("1", "true", "yes"):
        return "JOB_RADAR_PAUSED"
    if cfg.get("paused"):
        return "paused: true"
    until = cfg.get("pause_until")
    if until:
        until = until if isinstance(until, date) else date.fromisoformat(str(until))
        if (today or date.today()) <= until:
            return f"pause_until: {until.isoformat()}"
    return ""


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "job"


def tailor_main(argv: list[str]) -> int:
    from . import tailor
    from .models import Job

    ap = argparse.ArgumentParser(prog="job-radar tailor", description="Tailor your CV to jobs (ATS keywords + draft).")
    ap.add_argument("--cv", required=True, help="your CV: .md, .txt, .tex, .docx or .pdf")
    ap.add_argument("--profile", default="profile.yaml")
    ap.add_argument("--config", default="config.yaml", help="used with --top")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--posting", help="file with the job posting text")
    src.add_argument("--top", type=int, help="search now and tailor for the N best matching jobs")
    ap.add_argument("--title", default="", help="with --posting")
    ap.add_argument("--company", default="", help="with --posting")
    ap.add_argument("--url", default="", help="with --posting")
    ap.add_argument("--out", default="out/tailored", help="folder for the drafts (keep it out of git)")
    ap.add_argument("--llm", action="store_true", help="rewrite with Claude (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--career-ops", metavar="DIR", help="also append the jobs to DIR/data/pipeline.md")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")

    cv = tailor.read_cv(args.cv)
    profile = Profile.from_dict(load_yaml(args.profile), base_dir=Path(args.profile).parent) if Path(args.profile).exists() else Profile([])
    if args.posting:
        jobs = [Job("manual", "1", args.title or Path(args.posting).stem, args.company, args.url,
                    Path(args.posting).read_text(encoding="utf-8"))]
    else:
        cfg = load_yaml(args.config)
        cfg["search_terms"] = cfg.get("search_terms") or profile.target_roles
        cfg["_fields"] = profile.fields
        jobs = pipeline.dedupe(pipeline.collect(cfg))
        pipeline.analyze(jobs, profile)
        jobs, _ = pipeline.matches(jobs, cfg, profile)
        jobs = sorted(jobs, key=lambda j: j.score, reverse=True)[: args.top]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for i, job in enumerate(jobs, 1):
        rep = tailor.ats_report(cv, job, profile)
        draft = tailor.tailor_markdown(cv, job, rep, profile)
        if args.llm:
            try:
                draft = tailor.llm_tailor(cv, job, rep)
            except Exception as e:  # keep the offline draft
                print(f"WARNING Claude rewrite failed for '{job.title}': {e}", file=sys.stderr)
        name = f"{i:02d}-{_slug(job.company + '-' + job.title)}"
        (out / f"{name}.md").write_text(draft, encoding="utf-8")
        (out / f"{name}.report.json").write_text(json.dumps({"job": digest.job_dict(job), **rep.to_dict()},
                                                            ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{rep.score:3d}% ATS · {job.title} @ {job.company} -> {out / name}.md")
        print(f"      add: {', '.join(rep.add) or '-'} · gaps: {', '.join(rep.gaps) or '-'}")
    if args.career_ops:
        inbox = Path(args.career_ops, "data", "pipeline.md")
        inbox.parent.mkdir(parents=True, exist_ok=True)
        with inbox.open("a", encoding="utf-8") as f:
            f.write("\n".join(tailor.career_ops_pipeline_lines(jobs)) + "\n")
        print(f"Appended {len(jobs)} job(s) to {inbox}")
    return 0


def local_now(cfg: dict) -> datetime:
    """Now in config `timezone` (IANA name, e.g. America/Bogota); this computer's clock when it is
    missing, "local" or unknown (on GitHub Actions that clock is UTC)."""
    from zoneinfo import ZoneInfo
    tz = cfg.get("timezone")
    try:
        if tz and tz != "local":
            return datetime.now(ZoneInfo(tz))
    except Exception:
        pass
    return datetime.now().astimezone()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["tailor"]:
        return tailor_main(argv[1:])
    if argv[:1] == ["setup"]:
        from .setup import main as setup_main
        return setup_main(argv[1:])
    if argv[:1] in (["schedule"], ["unschedule"]):
        from . import local
        sp = argparse.ArgumentParser(prog=f"job-radar {argv[0]}")
        sp.add_argument("--every", type=float, default=10, help="hours between searches (default 10)")
        sp.add_argument("--at", type=local.parse_times, help="fixed local times instead, e.g. 08:00,18:00")
        a = sp.parse_args(argv[1:])
        print(local.schedule(a.every, at=a.at) if argv[0] == "schedule" else local.unschedule())
        return 0
    ap = argparse.ArgumentParser(prog="job-radar", description="Jobs scored against your profile, in a PDF on your computer.")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--profile", default="profile.yaml")
    ap.add_argument("--state", default="data/seen.json", help="file with already-sent jobs")
    ap.add_argument("--dry-run", action="store_true", help="search and print the jobs; no PDF, nothing saved")
    ap.add_argument("--json", action="store_true", help="print the selected jobs as JSON")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--home", help="folder with your config (used by the scheduler)")
    ap.add_argument("--every", type=float, help="only search if this many hours passed since the last search")
    ap.add_argument("--at", help="only search if one of these local times (08:00,18:00) passed since the last search")
    ap.add_argument("--log", help="also write messages to this file")
    args = ap.parse_args(argv)

    from . import local
    if args.home:
        os.chdir(args.home)
    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        sys.stderr = open(args.log, "a", encoding="utf-8")  # noqa: SIM115 (lives for the whole run)
        print(f"--- {datetime.now():%Y-%m-%d %H:%M}", file=sys.stderr)
    if args.every and not local.due(args.every):
        return 0
    if args.at and not local.due_at(local.parse_times(args.at)):
        return 0
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s",
                        stream=sys.stderr)
    cfg = load_yaml(args.config)
    why = paused(cfg)
    if why:
        print(f"Paused ({why}): nothing searched or sent.", file=sys.stderr)
        return 0
    profile_path = Path(args.profile)
    profile = Profile.from_dict(load_yaml(args.profile), base_dir=profile_path.parent)
    cfg["search_terms"] = cfg.get("search_terms") or profile.target_roles
    cfg["_fields"] = profile.fields
    from . import fx
    cfg["fx_to_usd"] = fx.resolve(cfg)
    seen = SeenStore(args.state, cfg.get("remember_days", 45))
    if (args.every or args.at) and not args.dry_run:
        local.mark_run()
    lang = cfg.get("ui_language", "en")

    jobs = pipeline.dedupe(pipeline.collect(cfg))
    pipeline.analyze(jobs, profile)
    selected, rejected = pipeline.select(jobs, cfg, profile, None if args.dry_run else seen)
    print(f"Collected: {len(jobs)} · selected: {len(selected)} · rejected: {dict(rejected)}", file=sys.stderr)
    if args.json:
        print(json.dumps([digest.job_dict(j) for j in selected], ensure_ascii=False, indent=1))
    if not selected:
        return 0

    for j in selected:
        j.usd_month = j.monthly_salary_usd(cfg["fx_to_usd"])
    head = digest.header(len(selected), lang, f"{local_now(cfg):%d/%m %H:%M}")
    if args.dry_run:
        if not args.json:
            print(digest.preview(selected, head, lang))
        return 0

    from . import report_pdf
    try:
        path = report_pdf.save(selected, cfg, profile.languages, lang, local_now(cfg).replace(tzinfo=None))
    except Exception as e:
        print(f"ERROR could not write the PDF: {e}", file=sys.stderr)
        return 1
    print(f"PDF: {path}", file=sys.stderr)
    for j in selected:  # remembered only once the PDF exists, so nothing is lost if it fails
        seen.add(j.key)
        if j.same_key:
            seen.add(j.same_key)
    seen.save()
    if cfg.get("notify", True):
        from .notify import desktop
        desktop.send(len(selected), path, lang)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
