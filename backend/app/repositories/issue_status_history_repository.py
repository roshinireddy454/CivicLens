import uuid

from sqlalchemy.orm import Session

from app.models.civic_issue import IssueStatus
from app.models.issue_status_history import IssueStatusHistory


class IssueStatusHistoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        issue_id: uuid.UUID,
        old_status: IssueStatus | None,
        new_status: IssueStatus,
        changed_by: uuid.UUID | None,
        comment: str | None,
    ) -> IssueStatusHistory:
        entry = IssueStatusHistory(
            issue_id=issue_id,
            old_status=old_status,
            new_status=new_status,
            changed_by=changed_by,
            comment=comment,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry
