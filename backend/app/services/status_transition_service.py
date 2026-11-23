import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.civic_issue import CivicIssue, IssueStatus
from app.repositories.issue_status_history_repository import IssueStatusHistoryRepository
from app.repositories.user_repository import UserRepository
from app.services.notification_service import NotificationService

STATUS_LABELS = {
    IssueStatus.ACKNOWLEDGED: "Acknowledged",
    IssueStatus.IN_PROGRESS: "In Progress",
    IssueStatus.CLOSED: "Closed",
}

TIMESTAMP_FIELD_BY_STATUS = {
    IssueStatus.ACKNOWLEDGED: "acknowledged_at",
    IssueStatus.ASSIGNED: "assigned_at",
    IssueStatus.IN_PROGRESS: "in_progress_at",
    IssueStatus.RESOLVED: "resolved_at",
    IssueStatus.VERIFIED: "verified_at",
    IssueStatus.CLOSED: "closed_at",
}

# Valid forward transitions an officer/admin may trigger via the generic status endpoint.
# RESOLVED is handled by its own endpoint (requires evidence); VERIFIED/CLOSED/REOPENED are
# handled by the citizen verification endpoint.
VALID_OFFICER_TRANSITIONS: dict[IssueStatus, set[IssueStatus]] = {
    IssueStatus.ASSIGNED: {IssueStatus.ACKNOWLEDGED},
    IssueStatus.ACKNOWLEDGED: {IssueStatus.IN_PROGRESS},
    IssueStatus.REOPENED: {IssueStatus.IN_PROGRESS},
}


def transition_status(
    db: Session,
    issue: CivicIssue,
    new_status: IssueStatus,
    changed_by: uuid.UUID | None,
    comment: str | None = None,
) -> CivicIssue:
    old_status = issue.status
    issue.status = new_status

    timestamp_field = TIMESTAMP_FIELD_BY_STATUS.get(new_status)
    if timestamp_field is not None:
        setattr(issue, timestamp_field, datetime.now(timezone.utc))

    db.commit()
    db.refresh(issue)

    IssueStatusHistoryRepository(db).create(
        issue_id=issue.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=changed_by,
        comment=comment,
    )

    _notify_reporter(db, issue, new_status)

    return issue


def _notify_reporter(db: Session, issue: CivicIssue, new_status: IssueStatus) -> None:
    # VERIFIED is a transient state immediately followed by CLOSED in the same
    # request (see the citizen-verification route), so it's skipped here to
    # avoid sending two notifications back to back for one citizen action.
    if new_status == IssueStatus.VERIFIED:
        return

    reporter = UserRepository(db).get_by_id(issue.reported_by)
    if reporter is None:
        return

    notifications = NotificationService(db)

    if new_status == IssueStatus.ASSIGNED and issue.department_name:
        notifications.notify_assigned(reporter, issue, issue.department_name)
    elif new_status == IssueStatus.RESOLVED:
        notifications.notify_resolved(reporter, issue)
    elif new_status == IssueStatus.REOPENED:
        notifications.notify_reopened(reporter, issue)
    elif new_status in STATUS_LABELS:
        notifications.notify_status_changed(reporter, issue, STATUS_LABELS[new_status])
