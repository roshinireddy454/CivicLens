import re
import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import or_
from sqlalchemy.orm import Query, Session

from app.models.civic_issue import CivicIssue, IssueCategory, IssuePriority, IssueSeverity, IssueStatus


@dataclass
class IssueFilters:
    category: IssueCategory | None = None
    severity: IssueSeverity | None = None
    status: IssueStatus | None = None
    priority: IssuePriority | None = None
    department_id: uuid.UUID | None = None
    search: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None


class IssueRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **fields) -> CivicIssue:
        issue = CivicIssue(**fields)
        self.db.add(issue)
        self.db.commit()
        self.db.refresh(issue)
        return issue

    def increment_report_count(self, issue: CivicIssue, new_priority: IssuePriority | None) -> CivicIssue:
        issue.report_count += 1
        if new_priority is not None:
            issue.priority = new_priority
        self.db.commit()
        self.db.refresh(issue)
        return issue

    def get_by_id(self, issue_id: uuid.UUID) -> CivicIssue | None:
        return self.db.get(CivicIssue, issue_id)

    def list_by_reporter(
        self, reporter_id: uuid.UUID, page: int, page_size: int, filters: IssueFilters | None = None
    ) -> tuple[list[CivicIssue], int]:
        base_query = self.db.query(CivicIssue).filter(CivicIssue.reported_by == reporter_id)
        return self._paginate(self._apply_filters(base_query, filters), page, page_size)

    def list_by_department(
        self, department_id: uuid.UUID | None, page: int, page_size: int, filters: IssueFilters | None = None
    ) -> tuple[list[CivicIssue], int]:
        if department_id is None:
            return [], 0
        base_query = self.db.query(CivicIssue).filter(CivicIssue.department_id == department_id)
        return self._paginate(self._apply_filters(base_query, filters), page, page_size)

    def list_all(
        self, page: int, page_size: int, filters: IssueFilters | None = None
    ) -> tuple[list[CivicIssue], int]:
        base_query = self.db.query(CivicIssue)
        return self._paginate(self._apply_filters(base_query, filters), page, page_size)

    def _apply_filters(self, query: Query, filters: IssueFilters | None) -> Query:
        if filters is None:
            return query

        if filters.category is not None:
            query = query.filter(CivicIssue.category == filters.category)
        if filters.severity is not None:
            query = query.filter(CivicIssue.severity == filters.severity)
        if filters.status is not None:
            query = query.filter(CivicIssue.status == filters.status)
        if filters.priority is not None:
            query = query.filter(CivicIssue.priority == filters.priority)
        if filters.department_id is not None:
            query = query.filter(CivicIssue.department_id == filters.department_id)
        if filters.date_from is not None:
            query = query.filter(CivicIssue.created_at >= filters.date_from)
        if filters.date_to is not None:
            query = query.filter(CivicIssue.created_at <= filters.date_to)

        if filters.search:
            like = f"%{filters.search}%"
            conditions = [CivicIssue.title.ilike(like), CivicIssue.description.ilike(like)]
            # Allow searching by reference code (e.g. "CIVIC-2026-000004") via its
            # trailing sequence number, since reference_code isn't a real column.
            match = re.search(r"(\d{4,})$", filters.search.strip())
            if match:
                conditions.append(CivicIssue.sequence_number == int(match.group(1)))
            query = query.filter(or_(*conditions))

        return query

    def _paginate(self, base_query: Query, page: int, page_size: int) -> tuple[list[CivicIssue], int]:
        total = base_query.count()
        items = (
            base_query.order_by(CivicIssue.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total
