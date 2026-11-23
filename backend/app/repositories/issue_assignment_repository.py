import uuid

from sqlalchemy.orm import Session

from app.models.issue_assignment import IssueAssignment


class IssueAssignmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        issue_id: uuid.UUID,
        department_id: uuid.UUID | None,
        assigned_to: uuid.UUID | None,
        reason: str | None,
    ) -> IssueAssignment:
        entry = IssueAssignment(
            issue_id=issue_id,
            department_id=department_id,
            assigned_to=assigned_to,
            reason=reason,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry
