import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models.civic_issue import CivicIssue, IssueStatus
from app.repositories.duplicate_report_repository import DuplicateReportRepository
from app.repositories.issue_assignment_repository import IssueAssignmentRepository
from app.repositories.issue_repository import IssueRepository
from app.repositories.issue_status_history_repository import IssueStatusHistoryRepository
from app.repositories.user_repository import UserRepository
from app.schemas.issue import IssueCreate
from app.services.ai_triage_service import AITriageService
from app.services.duplicate_detection_service import DuplicateCandidate, compute_image_phash, find_likely_duplicate
from app.services.notification_service import NotificationService
from app.services.priority_engine import calculate_priority
from app.services.storage_service import get_storage_service
from app.utils.file_validation import validate_image


class DuplicateDetectedError(Exception):
    def __init__(self, candidate: DuplicateCandidate):
        self.candidate = candidate


class IssueService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = IssueRepository(db)
        self.duplicate_repo = DuplicateReportRepository(db)
        self.status_history_repo = IssueStatusHistoryRepository(db)
        self.assignment_repo = IssueAssignmentRepository(db)
        self.user_repo = UserRepository(db)
        self.notifications = NotificationService(db)
        self.storage = get_storage_service()
        self.triage = AITriageService(db)

    def create_issue(
        self,
        data: IssueCreate,
        image: UploadFile,
        reported_by: uuid.UUID,
        duplicate_of: uuid.UUID | None = None,
    ) -> CivicIssue:
        validate_image(image)
        image_bytes = image.file.read()
        image_phash = compute_image_phash(image_bytes)

        if duplicate_of is None:
            candidate = find_likely_duplicate(
                self.db,
                category=data.category,
                latitude=data.latitude,
                longitude=data.longitude,
                image_phash=image_phash,
            )
            if candidate is not None:
                raise DuplicateDetectedError(candidate)

        image_url = self.storage.upload_image(image_bytes, filename=image.filename or "photo.jpg", folder="issues")

        triage_result = self.triage.analyze(
            image_bytes=image_bytes, description=data.description, category=data.category
        )

        issue = self.repo.create(
            title=data.title,
            description=data.description,
            category=data.category,
            latitude=data.latitude,
            longitude=data.longitude,
            address=data.address,
            image_url=image_url,
            image_phash=image_phash,
            reported_by=reported_by,
            severity=triage_result.severity,
            priority=triage_result.priority,
            status=triage_result.status,
            ai_category=triage_result.ai_category,
            ai_severity=triage_result.ai_severity,
            ai_confidence=triage_result.ai_confidence,
            ai_summary=triage_result.ai_summary,
            department_id=triage_result.department_id,
        )

        self.status_history_repo.create(
            issue_id=issue.id,
            old_status=None,
            new_status=IssueStatus.REPORTED,
            changed_by=None,
            comment="Citizen submitted this report.",
        )

        if issue.status != IssueStatus.REPORTED:
            final_comment = (
                f"Automatically routed to {issue.department_name}."
                if issue.department_id
                else "AI classification completed but no department mapping was found."
            )
            if issue.status == IssueStatus.NEEDS_REVIEW:
                final_comment = triage_result.ai_summary or "Queued for human review due to low AI confidence."

            self.status_history_repo.create(
                issue_id=issue.id,
                old_status=IssueStatus.REPORTED,
                new_status=issue.status,
                changed_by=None,
                comment=final_comment,
            )

        if issue.department_id is not None:
            self.assignment_repo.create(
                issue_id=issue.id,
                department_id=issue.department_id,
                assigned_to=None,
                reason="Automatically routed based on AI classification.",
            )

        reporter = self.user_repo.get_by_id(reported_by)
        if reporter is not None:
            self.notifications.notify_report_created(reporter, issue)
            if issue.status == IssueStatus.ASSIGNED and issue.department_name:
                self.notifications.notify_assigned(reporter, issue, issue.department_name)

        if duplicate_of is not None:
            self._link_as_duplicate(new_issue=issue, original_issue_id=duplicate_of)

        return issue

    def _link_as_duplicate(self, new_issue: CivicIssue, original_issue_id: uuid.UUID) -> None:
        original = self.repo.get_by_id(original_issue_id)
        if original is None:
            return

        new_priority = calculate_priority(original.severity, report_count=original.report_count + 1)
        self.repo.increment_report_count(original, new_priority)

        self.duplicate_repo.create(
            original_issue_id=original.id,
            duplicate_issue_id=new_issue.id,
            similarity_score=1.0,
            detection_reason="Citizen confirmed this as an additional report of an existing issue.",
        )
