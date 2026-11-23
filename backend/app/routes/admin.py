import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.middleware.auth_middleware import require_roles
from app.models.civic_issue import CivicIssue, IssuePriority, IssueStatus
from app.models.user import User, UserRole
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.issue_repository import IssueRepository
from app.repositories.user_repository import UserRepository
from app.schemas.admin import (
    AdminSummary,
    AdminUserCreate,
    AdminUserOut,
    AdminUserUpdate,
    AuditLogItem,
    IssueOverrideRequest,
    PaginatedAuditLog,
)
from app.schemas.issue import IssueOut
from app.services.audit_service import record_audit
from app.services.issue_presenter import to_issue_out
from app.services.priority_engine import calculate_priority
from app.services.sla_engine import calculate_sla
from app.utils.security import hash_password

router = APIRouter(prefix="/api/admin", tags=["admin"])

RESOLVED_STATUSES = (IssueStatus.RESOLVED, IssueStatus.VERIFIED, IssueStatus.CLOSED)


@router.get("/summary", response_model=AdminSummary)
def admin_summary(
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> AdminSummary:
    """High-level counts for the admin dashboard landing view."""
    total_issues = db.query(CivicIssue).count()
    ai_pending_review = db.query(CivicIssue).filter(CivicIssue.status == IssueStatus.NEEDS_REVIEW).count()
    unassigned_issues = (
        db.query(CivicIssue)
        .filter(CivicIssue.department_id.is_(None))
        .filter(CivicIssue.status.notin_(RESOLVED_STATUSES))
        .count()
    )
    high_priority_issues = (
        db.query(CivicIssue)
        .filter(CivicIssue.priority == IssuePriority.P1)
        .filter(CivicIssue.status.notin_(RESOLVED_STATUSES))
        .count()
    )
    open_issues = db.query(CivicIssue).filter(CivicIssue.status.notin_(RESOLVED_STATUSES)).all()
    sla_breaches = sum(1 for issue in open_issues if calculate_sla(issue).sla_status == "BREACHED")

    return AdminSummary(
        total_issues=total_issues,
        ai_pending_review=ai_pending_review,
        unassigned_issues=unassigned_issues,
        sla_breaches=sla_breaches,
        high_priority_issues=high_priority_issues,
    )


@router.patch("/issues/{issue_id}/override", response_model=IssueOut)
def override_issue(
    issue_id: uuid.UUID,
    payload: IssueOverrideRequest,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Override the AI's classification (category/severity/priority) and/or
    reassign the department. Every changed field is recorded in the audit log."""
    issue = IssueRepository(db).get_by_id(issue_id)
    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "error": {"code": "ISSUE_NOT_FOUND", "message": "Issue not found."}},
        )

    changes: dict[str, tuple[str | None, str | None]] = {}

    if payload.category is not None and payload.category != issue.category:
        changes["category"] = (issue.category.value, payload.category.value)
        issue.category = payload.category

    if payload.severity is not None and payload.severity != issue.severity:
        changes["severity"] = (issue.severity.value if issue.severity else None, payload.severity.value)
        issue.severity = payload.severity
        new_priority = calculate_priority(payload.severity, report_count=issue.report_count)
        if new_priority != issue.priority:
            changes["priority"] = (issue.priority.value if issue.priority else None, new_priority.value if new_priority else None)
            issue.priority = new_priority

    if payload.priority is not None and payload.priority != issue.priority:
        changes["priority"] = (issue.priority.value if issue.priority else None, payload.priority.value)
        issue.priority = payload.priority

    if payload.department_id is not None and payload.department_id != issue.department_id:
        old_department_name = issue.department_name
        issue.department_id = payload.department_id
        db.commit()
        db.refresh(issue)
        changes["department"] = (old_department_name, issue.department_name)

    if not changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"success": False, "error": {"code": "NO_CHANGES", "message": "No fields were changed."}},
        )

    db.commit()
    db.refresh(issue)

    for field, (old_value, new_value) in changes.items():
        record_audit(
            db,
            admin_id=current_user.id,
            action="OVERRIDE_ISSUE_CLASSIFICATION",
            entity_type="CivicIssue",
            entity_id=issue.id,
            previous_value={"field": field, "value": old_value},
            new_value={"field": field, "value": new_value},
        )

    return to_issue_out(issue, current_user)


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> list[AdminUserOut]:
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [AdminUserOut.model_validate(u) for u in users]


@router.post("/users", response_model=AdminUserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: AdminUserCreate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    """Create an officer or admin account. Citizens self-register via /api/auth/register."""
    user_repo = UserRepository(db)
    if user_repo.get_by_email(payload.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": {"code": "EMAIL_TAKEN", "message": "An account with this email already exists."},
            },
        )

    new_user = user_repo.create(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        phone=None,
        role=payload.role,
    )
    if payload.department_id is not None:
        new_user.department_id = payload.department_id
        db.commit()
        db.refresh(new_user)

    record_audit(
        db,
        admin_id=current_user.id,
        action="CREATE_USER",
        entity_type="User",
        entity_id=new_user.id,
        new_value={"email": new_user.email, "role": new_user.role.value},
    )

    return AdminUserOut.model_validate(new_user)


@router.patch("/users/{user_id}", response_model=AdminUserOut)
def update_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    target = UserRepository(db).get_by_id(user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "error": {"code": "USER_NOT_FOUND", "message": "User not found."}},
        )

    changes: dict[str, tuple[str | None, str | None]] = {}

    if payload.role is not None and payload.role != target.role:
        changes["role"] = (target.role.value, payload.role.value)
        target.role = payload.role

    if payload.department_id is not None and payload.department_id != target.department_id:
        changes["department_id"] = (
            str(target.department_id) if target.department_id else None,
            str(payload.department_id),
        )
        target.department_id = payload.department_id

    if changes:
        db.commit()
        db.refresh(target)
        record_audit(
            db,
            admin_id=current_user.id,
            action="UPDATE_USER",
            entity_type="User",
            entity_id=target.id,
            previous_value={k: v[0] for k, v in changes.items()},
            new_value={k: v[1] for k, v in changes.items()},
        )

    return AdminUserOut.model_validate(target)


@router.get("/audit-log", response_model=PaginatedAuditLog)
def list_audit_log(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> PaginatedAuditLog:
    repo = AuditLogRepository(db)
    items, total = repo.list_all(page, page_size)

    admin_ids = {item.admin_id for item in items}
    admin_names = {u.id: u.name for u in db.query(User).filter(User.id.in_(admin_ids)).all()} if admin_ids else {}

    return PaginatedAuditLog(
        items=[
            AuditLogItem(
                id=entry.id,
                admin_id=entry.admin_id,
                admin_name=admin_names.get(entry.admin_id, "Unknown"),
                action=entry.action,
                entity_type=entry.entity_type,
                entity_id=entry.entity_id,
                previous_value=entry.previous_value,
                new_value=entry.new_value,
                created_at=entry.created_at,
            )
            for entry in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )
