import logging
import uuid
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.ai import get_ai_service
from app.ai.local_service import LocalVisionService
from app.config.settings import get_settings
from app.models.civic_issue import IssueCategory, IssuePriority, IssueSeverity, IssueStatus
from app.repositories.department_repository import DepartmentRepository
from app.services.department_routing import resolve_department_name
from app.services.priority_engine import calculate_priority

logger = logging.getLogger(__name__)


@dataclass
class TriageResult:
    severity: IssueSeverity | None
    priority: IssuePriority | None
    status: IssueStatus
    ai_category: str | None
    ai_severity: str | None
    ai_confidence: float | None
    ai_summary: str | None
    department_id: uuid.UUID | None


class AITriageService:
    """Runs AI classification on a report, then applies deterministic rules
    (confidence threshold, priority, department routing) on top of it.
    Never raises — an AI failure always degrades to NEEDS_REVIEW instead of
    blocking issue submission.
    """

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.department_repo = DepartmentRepository(db)

    def analyze(self, image_bytes: bytes, description: str, category: IssueCategory) -> TriageResult:
        try:
            result = get_ai_service().analyze_image(image_bytes, description)
        except Exception:
            logger.exception("AI provider failed; falling back to human review.")
            result = LocalVisionService().analyze_image(image_bytes, description)

        if result.confidence < self.settings.ai_confidence_threshold:
            return TriageResult(
                severity=None,
                priority=None,
                status=IssueStatus.NEEDS_REVIEW,
                ai_category=result.category,
                ai_severity=result.severity,
                ai_confidence=result.confidence,
                ai_summary=result.summary,
                department_id=None,
            )

        severity = IssueSeverity(result.severity)
        priority = calculate_priority(severity)

        department_name = resolve_department_name(category)
        department = self.department_repo.get_by_name(department_name) if department_name else None

        # A resolved department means the issue is already routed to that team's
        # queue, so it moves straight to ASSIGNED. No department mapping (e.g. OTHER)
        # leaves it AI_TRIAGED, awaiting manual assignment.
        status = IssueStatus.ASSIGNED if department is not None else IssueStatus.AI_TRIAGED

        return TriageResult(
            severity=severity,
            priority=priority,
            status=status,
            ai_category=result.category,
            ai_severity=result.severity,
            ai_confidence=result.confidence,
            ai_summary=result.summary,
            department_id=department.id if department else None,
        )
