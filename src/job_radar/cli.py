"""Command line.

    python -m job_radar --config config.yaml --profile profile.yaml            # search and send
    python -m job_radar --config config.yaml --profile profile.yaml --dry-run  # only print
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import digest, pipeline
from .scoring import Profile
from .store import SeenStore


def load_yaml(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="job-radar", description="Job alerts scored against your profile.")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--profile", default="profile.yaml")
    ap.add_argument("--state", default="data/seen.json", help="file with already-sent jobs")
    ap.add_argument("--dry-run", action="store_true", help="do not send or save: print the digest")
    ap.add_argument("--json", action="store_true", help="print the selected jobs as JSON")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    cfg = load_yaml(args.config)
    profile_path = Path(args.profile)
    profile = Profile.from_dict(load_yaml(args.profile), base_dir=profile_path.parent)
    seen = SeenStore(args.state, cfg.get("remember_days", 45))
    lang = cfg.get("ui_language", "en")

    jobs = pipeline.dedupe(pipeline.collect(cfg))
    pipeline.analyze(jobs, profile)
    selected, rejected = pipeline.select(jobs, cfg, profile, None if args.dry_run else seen)
    if cfg.get("dashboard_file") and not args.dry_run:
        from . import dashboard
        matching, _ = pipeline.matches(jobs, cfg, profile)
        dashboard.update(cfg["dashboard_file"], matching, cfg.get("dashboard_keep_days", 30))

    print(f"Collected: {len(jobs)} · selected: {len(selected)} · rejected: {dict(rejected)}", file=sys.stderr)
    if args.json:
        print(json.dumps([digest.job_dict(j) for j in selected], ensure_ascii=False, indent=1))
    if not selected:
        return 0

    head = digest.header(len(selected), lang, f"{datetime.now():%d/%m %H:%M}")
    channels = cfg.get("channels", ["telegram"])

    if args.dry_run:
        if not args.json:
            for m in digest.build_html_messages(selected, head, lang):
                print(m)
        return 0

    required_env = {"telegram": ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"], "email": ["SMTP_USER", "SMTP_PASSWORD"],
                    "discord": ["DISCORD_WEBHOOK_URL"], "slack": ["SLACK_WEBHOOK_URL"], "webhook": ["WEBHOOK_URL"]}
    ready = []
    for ch in channels:
        missing = [v for v in required_env.get(ch, []) if not os.environ.get(v)]
        if missing:
            print(f"WARNING channel '{ch}' skipped: set {', '.join(missing)} (see README)", file=sys.stderr)
        else:
            ready.append(ch)
    channels = ready

    errors = []
    for ch in channels:
        try:
            if ch == "telegram":
                from .notify import telegram
                telegram.send(digest.build_html_messages(selected, head, lang))
            elif ch == "email":
                from .notify import email
                email.send(head, digest.build_email_html(selected, head, lang), os.environ.get("EMAIL_TO"))
            elif ch == "discord":
                from .notify import webhooks
                webhooks.send_discord(digest.build_messages(selected, head, lang, "md", 1900))
            elif ch == "slack":
                from .notify import webhooks
                webhooks.send_slack(digest.build_messages(selected, head, lang, "md", 3500))
            elif ch == "webhook":
                from .notify import webhooks
                webhooks.send_json({"header": head, "count": len(selected),
                                    "jobs": [digest.job_dict(j) for j in selected],
                                    "text": digest.build_messages(selected, head, lang, "md", 10**6)[0]})
            else:
                errors.append(f"unknown channel: {ch}")
        except Exception as e:  # one failing channel never stops the others
            errors.append(f"{ch}: {e}")

    for err in errors:
        print(f"ERROR {err}", file=sys.stderr)
    if channels and len(errors) < len(channels):  # delivered through at least one channel
        for j in selected:
            seen.add(j.key)
        seen.save()
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
