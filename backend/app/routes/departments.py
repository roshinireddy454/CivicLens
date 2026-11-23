import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.middleware.auth_middleware import require_roles
from app.models.department import Department
from app.models.user import User, UserRole
from app.schemas.dashboard import DepartmentCreate, DepartmentOut, DepartmentStatistics, DepartmentUpdate
from app.services.audit_service import record_audit
from app.services.dashboard_service import get_department_statistics

router = APIRouter(prefix="/api/departments", tags=["departments"])


@router.get("", response_model=list[DepartmentOut])
def list_departments(db: Session = Depends(get_db)) -> list[DepartmentOut]:
    """Public list of civic departments."""
    departments = db.query(Department).order_by(Department.name).all()
    return [DepartmentOut.model_validate(d) for d in departments]


@router.get("/{department_id}/statistics", response_model=DepartmentStatistics)
def department_statistics(department_id: uuid.UUID, db: Session = Depends(get_db)) -> DepartmentStatistics:
    """Public performance statistics for a single department."""
    stats = get_department_statistics(db, department_id)
    if stats is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "error": {"code": "DEPARTMENT_NOT_FOUND", "message": "Department not found."}},
        )
    return DepartmentStatistics(**stats)


@router.post("", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
def create_department(
    payload: DepartmentCreate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> DepartmentOut:
    """Create a new civic department. Admin-only."""
    if db.query(Department).filter(Department.name == payload.name).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": {"code": "DEPARTMENT_EXISTS", "message": "A department with this name already exists."},
            },
        )

    department = Department(
        name=payload.name,
        description=payload.description,
        category=payload.category,
        contact_email=payload.contact_email,
    )
    db.add(department)
    db.commit()
    db.refresh(department)

    record_audit(
        db,
        admin_id=current_user.id,
        action="CREATE_DEPARTMENT",
        entity_type="Department",
        entity_id=department.id,
        new_value={"name": department.name, "category": department.category},
    )

    return DepartmentOut.model_validate(department)


@router.patch("/{department_id}", response_model=DepartmentOut)
def update_department(
    department_id: uuid.UUID,
    payload: DepartmentUpdate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> DepartmentOut:
    """Update a department's details. Admin-only."""
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "error": {"code": "DEPARTMENT_NOT_FOUND", "message": "Department not found."}},
        )

    changes: dict[str, tuple[str | None, str | None]] = {}
    for field in ("name", "description", "category", "contact_email"):
        value = getattr(payload, field)
        if value is not None and value != getattr(department, field):
            changes[field] = (getattr(department, field), value)
            setattr(department, field, value)

    if changes:
        db.commit()
        db.refresh(department)
        record_audit(
            db,
            admin_id=current_user.id,
            action="UPDATE_DEPARTMENT",
            entity_type="Department",
            entity_id=department.id,
            previous_value={k: v[0] for k, v in changes.items()},
            new_value={k: v[1] for k, v in changes.items()},
        )

    return DepartmentOut.model_validate(department)
