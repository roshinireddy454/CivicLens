import logging

from sqlalchemy.orm import Session

from app.models.civic_issue import CivicIssue
from app.models.notification import NotificationType
from app.models.user import User
from app.notifications import get_email_service
from app.repositories.notification_repository import NotificationRepository

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = NotificationRepository(db)
        self.email = get_email_service()

    def notify(self, user: User, issue: CivicIssue | None, type_: NotificationType, message: str) -> None:
        self.repo.create(user_id=user.id, issue_id=issue.id if issue else None, type_=type_, message=message)

        try:
            self.email.send(to_email=user.email, subject="CivicLens Update", body=message)
        except Exception:
            # Email is best-effort only — the in-app notification above is already
            # recorded, so a failed send here must never affect the caller's flow.
            logger.exception("Failed to send email notification to %s", user.email)

    def notify_report_created(self, user: User, issue: CivicIssue) -> None:
        self.notify(
            user,
            issue,
            NotificationType.REPORT_CREATED,
            f"Your civic issue {issue.reference_code} has been received.",
        )

    def notify_assigned(self, user: User, issue: CivicIssue, department_name: str) -> None:
        self.notify(
            user,
            issue,
            NotificationType.ASSIGNED,
            f"Your issue {issue.reference_code} has been assigned to {department_name}.",
        )

    def notify_status_changed(self, user: User, issue: CivicIssue, status_label: str) -> None:
        self.notify(
            user,
            issue,
            NotificationType.STATUS_CHANGED,
            f"Your issue {issue.reference_code} is now {status_label}.",
        )

    def notify_resolved(self, user: User, issue: CivicIssue) -> None:
        self.notify(
            user,
            issue,
            NotificationType.RESOLVED,
            f"Your issue {issue.reference_code} has been marked as resolved. Please verify.",
        )

    def notify_reopened(self, user: User, issue: CivicIssue) -> None:
        self.notify(
            user,
            issue,
            NotificationType.REOPENED,
            f"Your issue {issue.reference_code} has been reopened for further action.",
        )
