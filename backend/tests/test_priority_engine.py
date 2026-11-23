from app.models.civic_issue import IssuePriority, IssueSeverity
from app.services.priority_engine import calculate_priority


def test_priority_maps_directly_from_severity():
    assert calculate_priority(IssueSeverity.CRITICAL) == IssuePriority.P1
    assert calculate_priority(IssueSeverity.HIGH) == IssuePriority.P2
    assert calculate_priority(IssueSeverity.MEDIUM) == IssuePriority.P3
    assert calculate_priority(IssueSeverity.LOW) == IssuePriority.P4


def test_priority_is_none_without_severity():
    assert calculate_priority(None) is None


def test_high_duplicate_count_always_escalates_to_p1():
    assert calculate_priority(IssueSeverity.LOW, report_count=20) == IssuePriority.P1
    assert calculate_priority(IssueSeverity.MEDIUM, report_count=25) == IssuePriority.P1


def test_moderate_duplicate_count_escalates_low_priority_only():
    assert calculate_priority(IssueSeverity.LOW, report_count=5) == IssuePriority.P2
    assert calculate_priority(IssueSeverity.MEDIUM, report_count=5) == IssuePriority.P2
    # Already-urgent issues don't get "escalated" past their own base priority.
    assert calculate_priority(IssueSeverity.CRITICAL, report_count=5) == IssuePriority.P1


def test_low_duplicate_count_does_not_escalate():
    assert calculate_priority(IssueSeverity.LOW, report_count=1) == IssuePriority.P4
    assert calculate_priority(IssueSeverity.HIGH, report_count=4) == IssuePriority.P2
