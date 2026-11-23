import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.civic_issue import IssueCategory, IssuePriority, IssueSeverity, IssueStatus


class IssueCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=10, max_length=2000)
    category: IssueCategory
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    address: str | None = Field(default=None, max_length=500)


class StatusHistoryItem(BaseModel):
    old_status: IssueStatus | None
    new_status: IssueStatus
    comment: str | None
    timestamp: datetime

    class Config:
        from_attributes = True


class IssueOut(BaseModel):
    id: uuid.UUID
    reference_code: str
    title: str
    description: str
    category: IssueCategory
    severity: IssueSeverity | None
    priority: IssuePriority | None
    status: IssueStatus
    latitude: float
    longitude: float
    address: str | None
    image_url: str
    ai_summary: str | None
    department_name: str | None
    report_count: int
    resolution_notes: str | None
    resolution_image_url: str | None
    status_history: list[StatusHistoryItem]
    is_own_report: bool
    can_manage: bool
    sla_status: str
    sla_hours: float | None
    elapsed_hours: float | None
    remaining_hours: float | None
    sla_deadline: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class StatusUpdateRequest(BaseModel):
    new_status: IssueStatus
    comment: str | None = Field(default=None, max_length=1000)


class VerifyRequest(BaseModel):
    verified: bool


class AssignRequest(BaseModel):
    assigned_to: uuid.UUID
    reason: str | None = Field(default=None, max_length=500)


class DuplicateWarning(BaseModel):
    duplicate_issue_id: uuid.UUID
    reference_code: str
    title: str
    image_url: str
    similarity_score: float
    message: str


class IssueListItem(BaseModel):
    id: uuid.UUID
    reference_code: str
    title: str
    category: IssueCategory
    severity: IssueSeverity | None
    status: IssueStatus
    image_url: str
    sla_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class PaginatedIssues(BaseModel):
    items: list[IssueListItem]
    total: int
    page: int
    page_size: int
