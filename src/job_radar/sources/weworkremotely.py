"""We Work Remotely: public RSS feeds per category."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

import requests

from ..models import Job
from ._common import UA, html_text, log

FEED = "https://weworkremotely.com/categories/{}.rss"


def parse_feed(xml_text: str) -> list[Job]:
    jobs = []
    for item in ET.fromstring(xml_text).iter("item"):
        g = lambda tag: (item.findtext(tag) or "").strip()  # noqa: E731
        raw_title = g("title")
        company, _, title = raw_title.partition(": ")
        if not title:
            company, title = "", raw_title
        region = g("region") or g("country")
        try:
            posted = parsedate_to_datetime(g("pubDate")) if g("pubDate") else None
        except (TypeError, ValueError):
            posted = None
        jobs.append(Job(
            source="weworkremotely",
            id=g("guid") or g("link"),
            title=title,
            company=company,
            url=g("link") or g("guid"),
            description=html_text(g("description")),
            location=region or "Anywhere",
            countries=[region] if region else [],
            modality="remote",
            posted_at=posted,
            lang="en",
        ))
    return jobs


def fetch(categories: list[str]) -> list[Job]:
    jobs: list[Job] = []
    for cat in categories:
        try:
            r = requests.get(FEED.format(cat), headers=UA, timeout=30)
            r.raise_for_status()
            jobs += parse_feed(r.text)
        except Exception as e:
            log.warning("weworkremotely '%s' failed: %s", cat, e)
    return jobs
