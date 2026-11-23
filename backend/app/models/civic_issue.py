import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Identity, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class IssueCategory(str, enum.Enum):
    POTHOLE = "POTHOLE"
    ROAD_DAMAGE = "ROAD_DAMAGE"
    BROKEN_STREETLIGHT = "BROKEN_STREETLIGHT"
    GARBAGE = "GARBAGE"
    OVERFLOWING_BIN = "OVERFLOWING_BIN"
    WATER_LEAK = "WATER_LEAK"
    BLOCKED_DRAIN = "BLOCKED_DRAIN"
    DAMAGED_PUBLIC_INFRASTRUCTURE = "DAMAGED_PUBLIC_INFRASTRUCTURE"
    OTHER = "OTHER"


class IssueSeverity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class IssuePriority(str, enum.Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class IssueStatus(str, enum.Enum):
    REPORTED = "REPORTED"
    AI_TRIAGED = "AI_TRIAGED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    ASSIGNED = "ASSIGNED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"
    REOPENED = "REOPENED"


class CivicIssue(Base):
    __tablename__ = "civic_issues"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sequence_number: Mapped[int] = mapped_column(Integer, Identity(always=False, start=1), unique=True, nullable=False)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[IssueCategory] = mapped_column(Enum(IssueCategory, name="issue_category"), nullable=False)
    severity: Mapped[IssueSeverity | None] = mapped_column(Enum(IssueSeverity, name="issue_severity"), nullable=True)
    priority: Mapped[IssuePriority | None] = mapped_column(Enum(IssuePriority, name="issue_priority"), nullable=True)
    status: Mapped[IssueStatus] = mapped_column(
        Enum(IssueStatus, name="issue_status"), nullable=False, default=IssueStatus.REPORTED
    )

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)

    image_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    image_phash: Mapped[str | None] = mapped_column(String(32), nullable=True)
    report_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")

    ai_category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ai_severity: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ai_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    department_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("departments.id"), nullable=True
    )
    reported_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    assigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    in_progress_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolution_image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    department: Mapped["Department | None"] = relationship("Department", lazy="joined", viewonly=True)
    status_history: Mapped[list["IssueStatusHistory"]] = relationship(
        "IssueStatusHistory", order_by="IssueStatusHistory.timestamp", viewonly=True
    )

    @property
    def reference_code(self) -> str:
        year = self.created_at.year if self.created_at else datetime.utcnow().year
        return f"CIVIC-{year}-{self.sequence_number:06d}"

    @property
    def department_name(self) -> str | None:
        return self.department.name if self.department else None
