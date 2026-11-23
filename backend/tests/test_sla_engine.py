from datetime import datetime, timedelta, timezone

from app.models.civic_issue import CivicIssue, IssuePriority, IssueStatus
from app.services.sla_engine import calculate_sla


def _make_issue(priority, status=IssueStatus.ASSIGNED, created_at=None, resolved_at=None) -> CivicIssue:
    issue = CivicIssue()
    issue.priority = priority
    issue.status = status
    issue.created_at = created_at or datetime.now(timezone.utc)
    issue.resolved_at = resolved_at
    return issue


def test_no_priority_means_sla_not_applicable():
    issue = _make_issue(priority=None)
    assert calculate_sla(issue).sla_status == "NOT_APPLICABLE"


def test_on_time_well_within_sla_window():
    now = datetime.now(timezone.utc)
    # P1 SLA defaults to 24h; 1 hour elapsed is comfortably within it.
    issue = _make_issue(priority=IssuePriority.P1, created_at=now - timedelta(hours=1))
    assert calculate_sla(issue).sla_status == "ON_TIME"


def test_at_risk_past_configured_threshold_but_not_yet_breached():
    now = datetime.now(timezone.utc)
    # 20h of a 24h P1 SLA is past the 80% (19.2h) at-risk threshold but not breached.
    issue = _make_issue(priority=IssuePriority.P1, created_at=now - timedelta(hours=20))
    assert calculate_sla(issue).sla_status == "AT_RISK"


def test_breached_past_deadline_while_still_open():
    now = datetime.now(timezone.utc)
    issue = _make_issue(priority=IssuePriority.P1, created_at=now - timedelta(hours=25))
    result = calculate_sla(issue)
    assert result.sla_status == "BREACHED"
    assert result.remaining_hours is not None and result.remaining_hours < 0


def test_resolved_issue_is_judged_at_resolution_time_not_now():
    now = datetime.now(timezone.utc)
    created = now - timedelta(hours=200)  # long ago — "now" would look breached
    resolved = created + timedelta(hours=2)  # but it was actually resolved quickly
    issue = _make_issue(priority=IssuePriority.P1, status=IssueStatus.RESOLVED, created_at=created, resolved_at=resolved)
    assert calculate_sla(issue).sla_status == "ON_TIME"


def test_resolved_after_deadline_is_breached():
    created = datetime.now(timezone.utc) - timedelta(hours=200)
    resolved = created + timedelta(hours=48)  # well past the 24h P1 SLA
    issue = _make_issue(priority=IssuePriority.P1, status=IssueStatus.RESOLVED, created_at=created, resolved_at=resolved)
    assert calculate_sla(issue).sla_status == "BREACHED"
