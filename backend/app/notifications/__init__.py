from functools import lru_cache

from app.config.settings import get_settings
from app.notifications.base import EmailService
from app.notifications.console_service import ConsoleEmailService


@lru_cache
def get_email_service() -> EmailService:
    """Factory that returns the configured email provider. Falls back to the
    console (log-only) service when SMTP isn't configured, so the app works
    out of the box and email is purely optional, per the spec."""
    settings = get_settings()

    if settings.email_provider == "smtp" and settings.smtp_host:
        from app.notifications.smtp_service import SMTPEmailService

        return SMTPEmailService(
            host=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_username,
            password=settings.smtp_password,
            from_email=settings.smtp_from_email or settings.smtp_username,
            use_tls=settings.smtp_use_tls,
        )

    return ConsoleEmailService()
