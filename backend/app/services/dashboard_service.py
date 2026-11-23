import uuid
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.civic_issue import CivicIssue, IssueStatus
from app.models.department import Department
from app.services.sla_engine import calculate_sla

RESOLVED_STATUSES = (IssueStatus.RESOLVED, IssueStatus.VERIFIED, IssueStatus.CLOSED)
MAP_COORDINATE_PRECISION = 3  # ~110m grid, per spec: round public coordinates for anonymity


def _average_resolution_days(db: Session, extra_filter=None) -> float | None:
    query = db.query(func.avg(func.extract("epoch", CivicIssue.resolved_at - CivicIssue.created_at))).filter(
        CivicIssue.resolved_at.isnot(None)
    )
    if extra_filter is not None:
        query = query.filter(extra_filter)
    avg_seconds = query.scalar()
    return round(avg_seconds / 86400, 2) if avg_seconds is not None else None


def get_dashboard_statistics(db: Session) -> dict:
    total_issues = db.query(func.count(CivicIssue.id)).scalar() or 0
    resolved_issues = db.query(func.count(CivicIssue.id)).filter(CivicIssue.status.in_(RESOLVED_STATUSES)).scalar() or 0
    pending_issues = total_issues - resolved_issues
    resolution_rate = round((resolved_issues / total_issues) * 100, 1) if total_issues else 0.0

    category_rows = db.query(CivicIssue.category, func.count(CivicIssue.id)).group_by(CivicIssue.category).all()
    issues_by_category = [{"category": c.value, "count": n} for c, n in category_rows]

    severity_rows = (
        db.query(CivicIssue.severity, func.count(CivicIssue.id))
        .filter(CivicIssue.severity.isnot(None))
        .group_by(CivicIssue.severity)
        .all()
    )
    issues_by_severity = [{"severity": s.value, "count": n} for s, n in severity_rows]

    department_rows = (
        db.query(CivicIssue.department_id, func.count(CivicIssue.id)).group_by(CivicIssue.department_id).all()
    )
    department_names = {d.id: d.name for d in db.query(Department).all()}
    issues_by_department = [
        {"department_name": department_names.get(dept_id, "Unassigned") if dept_id else "Unassigned", "count": n}
        for dept_id, n in department_rows
    ]

    date_rows = (
        db.query(func.date(CivicIssue.created_at).label("date"), func.count(CivicIssue.id))
        .group_by(func.date(CivicIssue.created_at))
        .order_by(func.date(CivicIssue.created_at))
        .all()
    )
    issues_over_time = [{"date": str(d), "count": n} for d, n in date_rows]

    resolved_pairs = (
        db.query(CivicIssue.resolved_at, CivicIssue.created_at).filter(CivicIssue.resolved_at.isnot(None)).all()
    )
    buckets = {"<1 day": 0, "1-3 days": 0, "3-7 days": 0, ">7 days": 0}
    for resolved_at, created_at in resolved_pairs:
        days = (resolved_at - created_at).total_seconds() / 86400
        if days < 1:
            buckets["<1 day"] += 1
        elif days < 3:
            buckets["1-3 days"] += 1
        elif days < 7:
            buckets["3-7 days"] += 1
        else:
            buckets[">7 days"] += 1
    resolution_time_distribution = [{"bucket": k, "count": v} for k, v in buckets.items()]

    now = datetime.now(timezone.utc)
    open_issues = (
        db.query(CivicIssue)
        .filter(CivicIssue.status.notin_(RESOLVED_STATUSES))
        .order_by(CivicIssue.created_at.asc())
        .limit(5)
        .all()
    )
    longest_unresolved = [
        {
            "reference_code": issue.reference_code,
            "title": issue.title,
            "category": issue.category.value,
            "created_at": issue.created_at,
            "days_open": round((now - issue.created_at).total_seconds() / 86400, 1),
        }
        for issue in open_issues
    ]

    return {
        "total_issues": total_issues,
        "resolved_issues": resolved_issues,
        "pending_issues": pending_issues,
        "resolution_rate": resolution_rate,
        "average_resolution_time_days": _average_resolution_days(db),
        "issues_by_category": issues_by_category,
        "issues_by_severity": issues_by_severity,
        "issues_by_department": issues_by_department,
        "issues_over_time": issues_over_time,
        "resolution_time_distribution": resolution_time_distribution,
        "open_vs_resolved": {"open": pending_issues, "resolved": resolved_issues},
        "longest_unresolved": longest_unresolved,
    }


def get_map_issues(db: Session) -> list[dict]:
    issues = db.query(CivicIssue).all()
    return [
        {
            "id": issue.id,
            "reference_code": issue.reference_code,
            "category": issue.category.value,
            "status": issue.status.value,
            "latitude": round(issue.latitude, MAP_COORDINATE_PRECISION),
            "longitude": round(issue.longitude, MAP_COORDINATE_PRECISION),
        }
        for issue in issues
    ]


def get_department_statistics(db: Session, department_id: uuid.UUID) -> dict | None:
    department = db.get(Department, department_id)
    if department is None:
        return None

    base_query = db.query(CivicIssue).filter(CivicIssue.department_id == department_id)
    total_issues = base_query.count()
    resolved_issues = base_query.filter(CivicIssue.status.in_(RESOLVED_STATUSES)).count()
    pending_issues = total_issues - resolved_issues
    resolution_rate = round((resolved_issues / total_issues) * 100, 1) if total_issues else 0.0

    open_issues = base_query.filter(CivicIssue.status.notin_(RESOLVED_STATUSES)).all()
    sla_breaches = sum(1 for issue in open_issues if calculate_sla(issue).sla_status == "BREACHED")

    return {
        "department_id": department.id,
        "department_name": department.name,
        "total_issues": total_issues,
        "resolved_issues": resolved_issues,
        "pending_issues": pending_issues,
        "resolution_rate": resolution_rate,
        "average_resolution_time_days": _average_resolution_days(db, CivicIssue.department_id == department_id),
        "sla_breaches": sla_breaches,
    }
