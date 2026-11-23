from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.config.settings import get_settings
from app.models.civic_issue import CivicIssue, IssuePriority, IssueStatus

RESOLVED_STATUSES = (IssueStatus.RESOLVED, IssueStatus.VERIFIED, IssueStatus.CLOSED)


@dataclass
class SLAInfo:
    sla_status: str  # "NOT_APPLICABLE" | "ON_TIME" | "AT_RISK" | "BREACHED"
    sla_hours: float | None
    elapsed_hours: float | None
    remaining_hours: float | None
    sla_deadline: datetime | None


def _sla_hours_for_priority(priority: IssuePriority) -> float:
    settings = get_settings()
    return {
        IssuePriority.P1: settings.sla_hours_p1,
        IssuePriority.P2: settings.sla_hours_p2,
        IssuePriority.P3: settings.sla_hours_p3,
        IssuePriority.P4: settings.sla_hours_p4,
    }[priority]


def calculate_sla(issue: CivicIssue) -> SLAInfo:
    """Deterministic, rule-based SLA calculation — never left to the AI.

    For resolved/verified/closed issues, the SLA is judged against when the issue
    was actually resolved. For still-open issues, it's judged against now, and
    can be ON_TIME, AT_RISK (past the configurable threshold), or BREACHED.
    """
    if issue.priority is None:
        return SLAInfo(
            sla_status="NOT_APPLICABLE", sla_hours=None, elapsed_hours=None, remaining_hours=None, sla_deadline=None
        )

    settings = get_settings()
    sla_hours = _sla_hours_for_priority(issue.priority)
    deadline = issue.created_at + timedelta(hours=sla_hours)

    is_resolved = issue.status in RESOLVED_STATUSES
    reference_time = issue.resolved_at if (is_resolved and issue.resolved_at) else datetime.now(timezone.utc)
    elapsed_hours = (reference_time - issue.created_at).total_seconds() / 3600
    remaining_hours = sla_hours - elapsed_hours

    if is_resolved:
        sla_status = "BREACHED" if elapsed_hours > sla_hours else "ON_TIME"
    elif elapsed_hours >= sla_hours:
        sla_status = "BREACHED"
    elif elapsed_hours >= sla_hours * settings.sla_at_risk_threshold:
        sla_status = "AT_RISK"
    else:
        sla_status = "ON_TIME"

    return SLAInfo(
        sla_status=sla_status,
        sla_hours=sla_hours,
        elapsed_hours=round(elapsed_hours, 2),
        remaining_hours=round(remaining_hours, 2),
        sla_deadline=deadline,
    )
