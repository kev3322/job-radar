"""Webhook channels (no server of your own needed):

* webhook: generic JSON POST -> n8n, Make, Zapier, Pipedream... From there you can forward to
  WhatsApp, Slack, Notion, Google Sheets or anything else. Variable: WEBHOOK_URL.
* discord: a channel webhook (Channel settings > Integrations). Variable: DISCORD_WEBHOOK_URL.
* slack: an Incoming Webhook of a Slack app. Variable: SLACK_WEBHOOK_URL.
"""

from __future__ import annotations

import os
import time

import requests


def send_json(payload: dict, url: str | None = None) -> None:
    url = url or os.environ["WEBHOOK_URL"]
    headers = {}
    if os.environ.get("WEBHOOK_TOKEN"):  # optional: n8n "Header Auth"
        headers["Authorization"] = f"Bearer {os.environ['WEBHOOK_TOKEN']}"
    requests.post(url, json=payload, headers=headers, timeout=30).raise_for_status()


def send_discord(messages: list[str], url: str | None = None) -> None:
    url = url or os.environ["DISCORD_WEBHOOK_URL"]
    for m in messages:
        requests.post(url, json={"content": m[:2000]}, timeout=30).raise_for_status()
        time.sleep(1)


def send_slack(messages: list[str], url: str | None = None) -> None:
    url = url or os.environ["SLACK_WEBHOOK_URL"]
    for m in messages:
        requests.post(url, json={"text": m.replace("**", "*")}, timeout=30).raise_for_status()
        time.sleep(1)
