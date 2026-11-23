from app.models.civic_issue import IssuePriority, IssueSeverity

SEVERITY_TO_PRIORITY: dict[IssueSeverity, IssuePriority] = {
    IssueSeverity.CRITICAL: IssuePriority.P1,
    IssueSeverity.HIGH: IssuePriority.P2,
    IssueSeverity.MEDIUM: IssuePriority.P3,
    IssueSeverity.LOW: IssuePriority.P4,
}


def calculate_priority(severity: IssueSeverity | None, report_count: int = 1) -> IssuePriority | None:
    """Deterministic, rule-based priority — never left to the AI to decide.

    Base priority comes from severity; a high number of duplicate reports for the
    same underlying issue escalates it, reflecting greater public impact.
    """
    if severity is None:
        return None

    base = SEVERITY_TO_PRIORITY[severity]

    if report_count >= 20:
        return IssuePriority.P1
    if report_count >= 5 and base in (IssuePriority.P3, IssuePriority.P4):
        return IssuePriority.P2

    return base
