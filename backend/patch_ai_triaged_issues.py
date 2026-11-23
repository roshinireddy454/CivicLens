"""One-off data patch (run once): issues created before this phase's AI-triage update
were left in AI_TRIAGED even though they already had a department resolved. New logic
moves such issues straight to ASSIGNED so the officer workflow can act on them.

Run with: python patch_ai_triaged_issues.py
"""

from app.config.database import SessionLocal
from app.models.civic_issue import CivicIssue, IssueStatus
from app.repositories.issue_assignment_repository import IssueAssignmentRepository
from app.services.status_transition_service import transition_status


def patch_ai_triaged_issues() -> None:
    db = SessionLocal()
    try:
        candidates = (
            db.query(CivicIssue)
            .filter(CivicIssue.status == IssueStatus.AI_TRIAGED)
            .filter(CivicIssue.department_id.isnot(None))
            .all()
        )

        if not candidates:
            print("No AI_TRIAGED issues with a department found. Nothing to patch.")
            return

        assignment_repo = IssueAssignmentRepository(db)

        for issue in candidates:
            transition_status(
                db,
                issue,
                IssueStatus.ASSIGNED,
                changed_by=None,
                comment=(
                    "Data patch: migrated to the updated AI-triage lifecycle "
                    "(auto-routed issues now move directly to Assigned)."
                ),
            )
            assignment_repo.create(
                issue_id=issue.id,
                department_id=issue.department_id,
                assigned_to=None,
                reason="Backfilled assignment record during data patch.",
            )
            print(f"Patched {issue.reference_code}: AI_TRIAGED -> ASSIGNED")
    finally:
        db.close()


if __name__ == "__main__":
    patch_ai_triaged_issues()
