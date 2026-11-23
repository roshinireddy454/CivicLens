import logging

from app.notifications.base import EmailService

logger = logging.getLogger(__name__)


class ConsoleEmailService(EmailService):
    """Default email backend: logs instead of sending. Used when no real email
    provider is configured, so the app works out of the box without requiring an
    external account — matches the same optional-provider pattern as AI/Storage."""

    def send(self, to_email: str, subject: str, body: str) -> None:
        logger.info("Email (not sent, no provider configured) -> %s | %s | %s", to_email, subject, body)
