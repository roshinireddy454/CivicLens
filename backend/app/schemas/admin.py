import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.civic_issue import IssueCategory, IssuePriority, IssueSeverity
from app.models.user import UserRole


class AdminSummary(BaseModel):
    total_issues: int
    ai_pending_review: int
    unassigned_issues: int
    sla_breaches: int
    high_priority_issues: int


class IssueOverrideRequest(BaseModel):
    category: IssueCategory | None = None
    severity: IssueSeverity | None = None
    priority: IssuePriority | None = None
    department_id: uuid.UUID | None = None


class AuditLogItem(BaseModel):
    id: uuid.UUID
    admin_id: uuid.UUID
    admin_name: str
    action: str
    entity_type: str
    entity_id: uuid.UUID
    previous_value: str | None
    new_value: str | None
    created_at: datetime


class PaginatedAuditLog(BaseModel):
    items: list[AuditLogItem]
    total: int
    page: int
    page_size: int


class AdminUserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: UserRole
    department_id: uuid.UUID | None = None


class AdminUserUpdate(BaseModel):
    role: UserRole | None = None
    department_id: uuid.UUID | None = None


class AdminUserOut(BaseModel):
    id: uuid.UUID
    name: str
    email: EmailStr
    role: UserRole
    department_id: uuid.UUID | None
    created_at: datetime

    class Config:
        from_attributes = True
