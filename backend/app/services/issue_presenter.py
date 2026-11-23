from app.models.civic_issue import CivicIssue
from app.models.user import User, UserRole
from app.schemas.issue import IssueListItem, IssueOut, StatusHistoryItem
from app.services.sla_engine import calculate_sla


def to_issue_out(issue: CivicIssue, current_user: User) -> IssueOut:
    is_admin = current_user.role == UserRole.ADMIN
    is_dept_officer = (
        current_user.role == UserRole.DEPARTMENT_OFFICER and current_user.department_id == issue.department_id
    )
    sla = calculate_sla(issue)

    return IssueOut(
        id=issue.id,
        reference_code=issue.reference_code,
        title=issue.title,
        description=issue.description,
        category=issue.category,
        severity=issue.severity,
        priority=issue.priority,
        status=issue.status,
        latitude=issue.latitude,
        longitude=issue.longitude,
        address=issue.address,
        image_url=issue.image_url,
        ai_summary=issue.ai_summary,
        department_name=issue.department_name,
        report_count=issue.report_count,
        resolution_notes=issue.resolution_notes,
        resolution_image_url=issue.resolution_image_url,
        status_history=[StatusHistoryItem.model_validate(h) for h in issue.status_history],
        is_own_report=issue.reported_by == current_user.id,
        can_manage=is_admin or is_dept_officer,
        sla_status=sla.sla_status,
        sla_hours=sla.sla_hours,
        elapsed_hours=sla.elapsed_hours,
        remaining_hours=sla.remaining_hours,
        sla_deadline=sla.sla_deadline,
        created_at=issue.created_at,
    )


def to_issue_list_item(issue: CivicIssue) -> IssueListItem:
    return IssueListItem(
        id=issue.id,
        reference_code=issue.reference_code,
        title=issue.title,
        category=issue.category,
        severity=issue.severity,
        status=issue.status,
        image_url=issue.image_url,
        sla_status=calculate_sla(issue).sla_status,
        created_at=issue.created_at,
    )


def require_can_manage(issue: CivicIssue, current_user: User) -> bool:
    is_admin = current_user.role == UserRole.ADMIN
    is_dept_officer = (
        current_user.role == UserRole.DEPARTMENT_OFFICER and current_user.department_id == issue.department_id
    )
    return is_admin or is_dept_officer
