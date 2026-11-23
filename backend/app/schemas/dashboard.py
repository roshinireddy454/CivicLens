import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class CategoryCount(BaseModel):
    category: str
    count: int


class SeverityCount(BaseModel):
    severity: str
    count: int


class DepartmentCount(BaseModel):
    department_name: str
    count: int


class DateCount(BaseModel):
    date: str
    count: int


class ResolutionBucket(BaseModel):
    bucket: str
    count: int


class LongestUnresolvedItem(BaseModel):
    reference_code: str
    title: str
    category: str
    created_at: datetime
    days_open: float


class DashboardStatistics(BaseModel):
    total_issues: int
    resolved_issues: int
    pending_issues: int
    resolution_rate: float
    average_resolution_time_days: float | None
    issues_by_category: list[CategoryCount]
    issues_by_severity: list[SeverityCount]
    issues_by_department: list[DepartmentCount]
    issues_over_time: list[DateCount]
    resolution_time_distribution: list[ResolutionBucket]
    open_vs_resolved: dict[str, int]
    longest_unresolved: list[LongestUnresolvedItem]


class MapIssueItem(BaseModel):
    id: uuid.UUID
    reference_code: str
    category: str
    status: str
    latitude: float
    longitude: float


class MapResponse(BaseModel):
    items: list[MapIssueItem]


class DepartmentOut(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    category: str
    contact_email: str | None

    class Config:
        from_attributes = True


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    category: str = Field(min_length=1, max_length=50)
    contact_email: EmailStr | None = None


class DepartmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    contact_email: EmailStr | None = None


class DepartmentStatistics(BaseModel):
    department_id: uuid.UUID
    department_name: str
    total_issues: int
    resolved_issues: int
    pending_issues: int
    resolution_rate: float
    average_resolution_time_days: float | None
    sla_breaches: int
