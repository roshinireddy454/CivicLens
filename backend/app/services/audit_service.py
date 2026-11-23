import json
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.repositories.audit_log_repository import AuditLogRepository


def record_audit(
    db: Session,
    admin_id: uuid.UUID,
    action: str,
    entity_type: str,
    entity_id: uuid.UUID,
    previous_value: Any = None,
    new_value: Any = None,
) -> None:
    """Records who did what to which entity, and its before/after values, for
    accountability. previous_value/new_value are JSON-serialized automatically."""
    AuditLogRepository(db).create(
        admin_id=admin_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        previous_value=json.dumps(previous_value, default=str) if previous_value is not None else None,
        new_value=json.dumps(new_value, default=str) if new_value is not None else None,
    )
