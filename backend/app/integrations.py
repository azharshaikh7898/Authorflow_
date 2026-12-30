import logging
import smtplib
from email.message import EmailMessage

from . import config

log = logging.getLogger("authorflow.integrations")


def send_email(to: str, subject: str, body: str) -> str:
    """Returns 'sent' or 'mock'. Raises if a configured server rejects the message."""
    if not config.SMTP_HOST:
        return "mock"
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = config.SMTP_FROM, to, subject
    msg.set_content(body)
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15) as server:
        server.starttls()
        if config.SMTP_USER:
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
        server.send_message(msg)
    return "sent"


def notify_n8n(event: str, data: dict) -> None:
    """Best effort: a webhook failure never breaks the main request."""
    if not config.N8N_WEBHOOK_URL:
        return
    try:
        import httpx

        httpx.post(config.N8N_WEBHOOK_URL, json={"event": event, **data}, timeout=5).raise_for_status()
    except Exception as exc:
        log.warning("n8n webhook failed: %s", type(exc).__name__)
