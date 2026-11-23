import uuid

from sqlalchemy.orm import Session

from app.models.duplicate_report import DuplicateReport


class DuplicateReportRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        original_issue_id: uuid.UUID,
        duplicate_issue_id: uuid.UUID,
        similarity_score: float,
        detection_reason: str,
    ) -> DuplicateReport:
        record = DuplicateReport(
            original_issue_id=original_issue_id,
            duplicate_issue_id=duplicate_issue_id,
            similarity_score=similarity_score,
            detection_reason=detection_reason,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record
