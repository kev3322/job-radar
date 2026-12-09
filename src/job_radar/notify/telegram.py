"""Telegram delivery through the (free) Bot API.

1. Talk to @BotFather on Telegram, create a bot and copy its token.
2. Send any message to your bot and open
   https://api.telegram.org/bot<TOKEN>/getUpdates to find your chat_id.
3. Store both as TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID (environment variables or secrets).
"""

from __future__ import annotations

import os
import time

import requests


def send(messages: list[str], token: str | None = None, chat_id: str | None = None,
         buttons: list[dict] | None = None) -> None:
    """`buttons`: one reply_markup per message (e.g. "Apply" URL buttons), optional."""
    token = token or os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = chat_id or os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    for n, msg in enumerate(messages):
        payload = {"chat_id": chat_id, "text": msg, "parse_mode": "HTML", "disable_web_page_preview": True}
        if buttons and n < len(buttons) and buttons[n].get("inline_keyboard"):
            payload["reply_markup"] = buttons[n]
        r = requests.post(url, json=payload, timeout=30)
        r.raise_for_status()
        time.sleep(1)  # Telegram allows ~1 message per second per chat
