"""Email delivery over SMTP.

With Gmail: turn on 2-Step Verification and create an "App password"
(myaccount.google.com/apppasswords). Use it as SMTP_PASSWORD, never your real password.
Variables: SMTP_HOST (smtp.gmail.com), SMTP_PORT (465), SMTP_USER, SMTP_PASSWORD, EMAIL_TO.
"""

from __future__ import annotations

import os
import smtplib
import ssl
from email.message import EmailMessage


def send(subject: str, html_body: str, to: str | None = None) -> None:
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]
    to = to or os.environ.get("EMAIL_TO", user)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to
    msg.set_content("Your email client does not display HTML. Open this message in another client.")
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP_SSL(host, port, context=ssl.create_default_context()) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)
