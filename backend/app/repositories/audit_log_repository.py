import uuid

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        admin_id: uuid.UUID,
        action: str,
        entity_type: str,
        entity_id: uuid.UUID,
        previous_value: str | None,
        new_value: str | None,
    ) -> AuditLog:
        entry = AuditLog(
            admin_id=admin_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            previous_value=previous_value,
            new_value=new_value,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def list_all(self, page: int, page_size: int) -> tuple[list[AuditLog], int]:
        base_query = self.db.query(AuditLog).order_by(AuditLog.created_at.desc())
        total = self.db.query(AuditLog).count()
        items = base_query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total
