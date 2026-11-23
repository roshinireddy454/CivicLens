from app.models.civic_issue import CivicIssue, IssueCategory, IssueStatus
from app.models.user import UserRole


def test_citizen_cannot_access_admin_summary(client, make_user, auth_headers):
    citizen = make_user(role=UserRole.CITIZEN)
    response = client.get("/api/admin/summary", headers=auth_headers(citizen))
    assert response.status_code == 403


def test_citizen_cannot_create_departments(client, make_user, auth_headers):
    citizen = make_user(role=UserRole.CITIZEN)
    response = client.post(
        "/api/departments",
        json={"name": "New Dept", "category": "TEST"},
        headers=auth_headers(citizen),
    )
    assert response.status_code == 403


def test_officer_cannot_manage_issue_outside_their_department(client, make_user, make_department, auth_headers, db_session):
    dept_a = make_department(name="Roads & Infrastructure")
    dept_b = make_department(name="Electrical")

    officer_b = make_user(role=UserRole.DEPARTMENT_OFFICER, department_id=dept_b.id)
    reporter = make_user(role=UserRole.CITIZEN)

    issue = CivicIssue(
        title="Pothole outside officer's department",
        description="This issue belongs to a different department than the acting officer.",
        category=IssueCategory.POTHOLE,
        latitude=17.4285,
        longitude=78.4134,
        image_url="http://example.com/photo.jpg",
        reported_by=reporter.id,
        department_id=dept_a.id,
        status=IssueStatus.ASSIGNED,
    )
    db_session.add(issue)
    db_session.commit()
    db_session.refresh(issue)

    response = client.post(
        f"/api/issues/{issue.id}/status",
        json={"new_status": "ACKNOWLEDGED"},
        headers=auth_headers(officer_b),
    )
    assert response.status_code == 403


def test_citizen_cannot_verify_someone_elses_issue(client, make_user, auth_headers, db_session):
    reporter = make_user(role=UserRole.CITIZEN)
    other_citizen = make_user(role=UserRole.CITIZEN)

    issue = CivicIssue(
        title="Someone else's issue",
        description="Only the original reporter should be able to verify this issue's resolution.",
        category=IssueCategory.POTHOLE,
        latitude=17.4285,
        longitude=78.4134,
        image_url="http://example.com/photo.jpg",
        reported_by=reporter.id,
        status=IssueStatus.RESOLVED,
    )
    db_session.add(issue)
    db_session.commit()
    db_session.refresh(issue)

    response = client.post(
        f"/api/issues/{issue.id}/verify",
        json={"verified": True},
        headers=auth_headers(other_citizen),
    )
    assert response.status_code == 403
