from abc import ABC, abstractmethod


class EmailService(ABC):
    @abstractmethod
    def send(self, to_email: str, subject: str, body: str) -> None:
        """Send an email. Implementations should raise on failure so callers can
        decide how to handle it — sending must never be assumed to have succeeded
        silently."""
