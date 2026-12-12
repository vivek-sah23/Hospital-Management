"""Email (SMTP, MailHog locally) and Google Chat webhook helpers."""
import logging
import smtplib
from email.message import EmailMessage

import json
import urllib.request

from app.core.config import settings

log = logging.getLogger(__name__)


def send_email(to: str, subject: str, text: str, html: str | None = None) -> bool:
    if not to:
        return False
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = settings.mail_from, to, subject
    msg.set_content(text)
    if html:
        msg.add_alternative(html, subtype="html")
    try:
        with smtplib.SMTP(settings.mail_host, settings.mail_port, timeout=10) as smtp:
            if settings.mail_use_tls:
                smtp.starttls()
            if settings.mail_username:
                smtp.login(settings.mail_username, settings.mail_password)
            smtp.send_message(msg)
        return True
    except Exception as e:  # never crash a job because mail is down
        log.warning("Email to %s failed: %s", to, e)
        return False


def send_gchat(text: str) -> bool:
    if not settings.gchat_webhook_url:
        return False
    try:
        req = urllib.request.Request(settings.gchat_webhook_url, data=json.dumps({"text": text}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10).close()
        return True
    except Exception as e:
        log.warning("Google Chat webhook failed: %s", e)
        return False
