"""
🔔 Async Email Service
Utility helpers to send Django email messages without blocking the request.
"""
import logging
import threading
from typing import Iterable, Optional

from django.core.mail import EmailMultiAlternatives, EmailMessage

logger = logging.getLogger(__name__)


def _send_email(message: EmailMessage, fail_silently: bool) -> None:
    """
    Internal helper executed in a background thread.
    """
    try:
        message.send(fail_silently=fail_silently)
        logger.info("✅ Email sent to %s", message.to)
    except Exception as exc:  # pragma: no cover - logging path
        logger.error("❌ Email send failed to %s: %s", message.to, exc)
        if not fail_silently:
            raise


def send_message_async(message: EmailMessage, *, fail_silently: bool = False) -> None:
    """
    Launch an async send for a pre-built EmailMessage / EmailMultiAlternatives.
    """
    thread = threading.Thread(
        target=_send_email,
        args=(message, fail_silently),
        daemon=True,
    )
    thread.start()


def send_mail_async(
    subject: str,
    message: str,
    from_email: str,
    recipient_list: Iterable[str],
    *,
    html_message: Optional[str] = None,
    fail_silently: bool = False,
) -> None:
    """
    Convenience wrapper matching django.core.mail.send_mail but asynchronous.
    """
    email = EmailMultiAlternatives(subject, message, from_email, recipient_list)
    if html_message:
        email.attach_alternative(html_message, "text/html")
    send_message_async(email, fail_silently=fail_silently)

