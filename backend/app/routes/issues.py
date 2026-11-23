import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.civic_issue import CivicIssue, IssueCategory, IssuePriority, IssueSeverity, IssueStatus
from app.models.user import User, UserRole
from app.repositories.issue_assignment_repository import IssueAssignmentRepository
from app.repositories.issue_repository import IssueFilters, IssueRepository
from app.repositories.user_repository import UserRepository
from app.schemas.issue import (
    AssignRequest,
    IssueCreate,
    IssueOut,
    PaginatedIssues,
    StatusUpdateRequest,
    VerifyRequest,
)
from app.services.issue_presenter import require_can_manage, to_issue_list_item, to_issue_out
from app.services.issue_service import DuplicateDetectedError, IssueService
from app.services.sla_engine import calculate_sla
from app.services.status_transition_service import VALID_OFFICER_TRANSITIONS, transition_status
from app.services.storage_service import get_storage_service
from app.utils.file_validation import validate_image

router = APIRouter(prefix="/api/issues", tags=["issues"])


def _require_can_manage(issue: CivicIssue, current_user: User) -> None:
    if not require_can_manage(issue, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {"code": "FORBIDDEN", "message": "You do not have permission to manage this issue."},
            },
        )


def _get_issue_or_404(repo: IssueRepository, issue_id: uuid.UUID) -> CivicIssue:
    issue = repo.get_by_id(issue_id)
    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {"code": "ISSUE_NOT_FOUND", "message": "The requested civic issue does not exist."},
            },
        )
    return issue


@router.post("", response_model=IssueOut, status_code=status.HTTP_201_CREATED)
def create_issue(
    title: Annotated[str, Form()],
    description: Annotated[str, Form()],
    category: Annotated[IssueCategory, Form()],
    latitude: Annotated[float, Form()],
    longitude: Annotated[float, Form()],
    address: Annotated[str | None, Form()] = None,
    duplicate_of: Annotated[str | None, Form()] = None,
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Create a new civic issue report with a photo, GPS location, and description.

    If a likely duplicate is found nearby and `duplicate_of` was not already confirmed
    by the citizen, responds with 409 and duplicate details instead of creating the issue.
    """
    data = IssueCreate(
        title=title,
        description=description,
        category=category,
        latitude=latitude,
        longitude=longitude,
        address=address,
    )
    service = IssueService(db)
    duplicate_of_uuid = uuid.UUID(duplicate_of) if duplicate_of else None

    try:
        issue = service.create_issue(data, image, reported_by=current_user.id, duplicate_of=duplicate_of_uuid)
    except DuplicateDetectedError as exc:
        candidate = exc.candidate
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": {
                    "code": "POSSIBLE_DUPLICATE",
                    "message": "A similar issue has already been reported nearby.",
                    "duplicate": {
                        "duplicate_issue_id": str(candidate.issue.id),
                        "reference_code": candidate.issue.reference_code,
                        "title": candidate.issue.title,
                        "image_url": candidate.issue.image_url,
                        "similarity_score": candidate.score,
                        "message": candidate.reason,
                    },
                },
            },
        ) from exc

    return to_issue_out(issue, current_user)


@router.get("", response_model=PaginatedIssues)
def list_issues(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    category: IssueCategory | None = None,
    severity: IssueSeverity | None = None,
    status_filter: IssueStatus | None = Query(default=None, alias="status"),
    priority: IssuePriority | None = None,
    department_id: uuid.UUID | None = None,
    sla_status: str | None = None,
    search: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedIssues:
    """List issues relevant to the current user: citizens see their own reports,
    department officers see their department's queue, admins see everything.
    Supports filtering by category/severity/status/priority/department/date range/
    text search, and (client-side computed) SLA status."""
    repo = IssueRepository(db)
    filters = IssueFilters(
        category=category,
        severity=severity,
        status=status_filter,
        priority=priority,
        department_id=department_id,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )

    def fetch(p: int, ps: int) -> tuple[list[CivicIssue], int]:
        if current_user.role == UserRole.ADMIN:
            return repo.list_all(p, ps, filters)
        if current_user.role == UserRole.DEPARTMENT_OFFICER:
            return repo.list_by_department(current_user.department_id, p, ps, filters)
        return repo.list_by_reporter(current_user.id, p, ps, filters)

    if sla_status:
        # SLA status is computed at request time (not a DB column), so filtering by
        # it means fetching the (already role/filter-scoped) set and paginating in
        # Python. Fine at this project's scale; would need a materialized SLA state
        # to stay index-friendly at much larger volumes.
        all_items, _ = fetch(1, 10_000)
        matched = [i for i in all_items if calculate_sla(i).sla_status == sla_status]
        total = len(matched)
        start = (page - 1) * page_size
        items = matched[start : start + page_size]
    else:
        items, total = fetch(page, page_size)

    return PaginatedIssues(
        items=[to_issue_list_item(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{issue_id}", response_model=IssueOut)
def get_issue(
    issue_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Get a single issue's tracking details.

    Any authenticated user may view any issue's tracking details — the response never
    exposes the reporter's identity or other private data, and citizens need to be able
    to view issues reported by others when the duplicate-detection flow points them to
    an existing report near their own.
    """
    repo = IssueRepository(db)
    issue = _get_issue_or_404(repo, issue_id)
    return to_issue_out(issue, current_user)


@router.post("/{issue_id}/status", response_model=IssueOut)
def update_status(
    issue_id: uuid.UUID,
    payload: StatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Move an issue to the next lifecycle status (e.g. Assigned -> Acknowledged,
    Acknowledged -> In Progress). Officers may only act on their own department's
    issues; resolving requires the dedicated /resolve endpoint with evidence."""
    repo = IssueRepository(db)
    issue = _get_issue_or_404(repo, issue_id)
    _require_can_manage(issue, current_user)

    allowed_next = VALID_OFFICER_TRANSITIONS.get(issue.status, set())
    if payload.new_status not in allowed_next:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_TRANSITION",
                    "message": f"Cannot move from {issue.status.value} to {payload.new_status.value}.",
                },
            },
        )

    updated = transition_status(db, issue, payload.new_status, changed_by=current_user.id, comment=payload.comment)
    return to_issue_out(updated, current_user)


@router.post("/{issue_id}/resolve", response_model=IssueOut)
def resolve_issue(
    issue_id: uuid.UUID,
    resolution_notes: Annotated[str, Form(min_length=5, max_length=2000)],
    resolution_image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Mark an In Progress issue as Resolved, with photo evidence and notes required."""
    repo = IssueRepository(db)
    issue = _get_issue_or_404(repo, issue_id)
    _require_can_manage(issue, current_user)

    if issue.status != IssueStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_TRANSITION",
                    "message": "Only issues that are In Progress can be marked Resolved.",
                },
            },
        )

    validate_image(resolution_image)
    image_bytes = resolution_image.file.read()
    storage = get_storage_service()
    resolution_image_url = storage.upload_image(
        image_bytes, filename=resolution_image.filename or "resolution.jpg", folder="resolutions"
    )

    issue.resolution_notes = resolution_notes
    issue.resolution_image_url = resolution_image_url
    db.commit()

    updated = transition_status(
        db, issue, IssueStatus.RESOLVED, changed_by=current_user.id, comment="Marked resolved with evidence."
    )
    return to_issue_out(updated, current_user)


@router.post("/{issue_id}/verify", response_model=IssueOut)
def verify_issue(
    issue_id: uuid.UUID,
    payload: VerifyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Citizen verification of a Resolved issue: confirms Closed, or Reopens it."""
    repo = IssueRepository(db)
    issue = _get_issue_or_404(repo, issue_id)

    if issue.reported_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {"code": "FORBIDDEN", "message": "Only the original reporter can verify this issue."},
            },
        )

    if issue.status != IssueStatus.RESOLVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {"code": "INVALID_TRANSITION", "message": "This issue is not awaiting verification."},
            },
        )

    if payload.verified:
        transition_status(
            db, issue, IssueStatus.VERIFIED, changed_by=current_user.id, comment="Citizen confirmed the fix."
        )
        updated = transition_status(
            db,
            issue,
            IssueStatus.CLOSED,
            changed_by=current_user.id,
            comment="Automatically closed after citizen verification.",
        )
    else:
        updated = transition_status(
            db,
            issue,
            IssueStatus.REOPENED,
            changed_by=current_user.id,
            comment="Citizen reported the issue is still unresolved.",
        )

    return to_issue_out(updated, current_user)


@router.post("/{issue_id}/assign", response_model=IssueOut)
def assign_issue(
    issue_id: uuid.UUID,
    payload: AssignRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssueOut:
    """Assign (or reassign) an issue to a specific department officer. Admin-only."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"success": False, "error": {"code": "FORBIDDEN", "message": "Only admins can assign issues."}},
        )

    repo = IssueRepository(db)
    issue = _get_issue_or_404(repo, issue_id)

    officer = UserRepository(db).get_by_id(payload.assigned_to)
    if officer is None or officer.role != UserRole.DEPARTMENT_OFFICER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {"code": "INVALID_ASSIGNEE", "message": "assigned_to must be an existing department officer."},
            },
        )

    issue.assigned_to = officer.id
    db.commit()
    db.refresh(issue)

    IssueAssignmentRepository(db).create(
        issue_id=issue.id,
        department_id=issue.department_id,
        assigned_to=officer.id,
        reason=payload.reason,
    )

    return to_issue_out(issue, current_user)
