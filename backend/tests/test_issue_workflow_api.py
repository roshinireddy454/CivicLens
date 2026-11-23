from app.models.user import UserRole
from tests.conftest import make_test_image_bytes


def _create_issue(client, headers):
    return client.post(
        "/api/issues",
        data={
            "title": "Pothole on Main Street",
            "description": "A large pothole causing traffic issues near the market.",
            "category": "POTHOLE",
            "latitude": "17.4285",
            "longitude": "78.4134",
        },
        files={"image": ("pothole.jpg", make_test_image_bytes(seed=0), "image/jpeg")},
        headers=headers,
    )


def test_full_lifecycle_including_reopen_and_resume(client, make_user, make_department, auth_headers):
    dept = make_department(name="Roads & Infrastructure")
    citizen = make_user(role=UserRole.CITIZEN)
    officer = make_user(role=UserRole.DEPARTMENT_OFFICER, department_id=dept.id)

    citizen_headers = auth_headers(citizen)
    officer_headers = auth_headers(officer)

    create_response = _create_issue(client, citizen_headers)
    assert create_response.status_code == 201
    issue = create_response.json()
    assert issue["status"] == "ASSIGNED"
    assert issue["department_name"] == "Roads & Infrastructure"
    issue_id = issue["id"]

    ack_response = client.post(
        f"/api/issues/{issue_id}/status", json={"new_status": "ACKNOWLEDGED"}, headers=officer_headers
    )
    assert ack_response.status_code == 200
    assert ack_response.json()["status"] == "ACKNOWLEDGED"

    progress_response = client.post(
        f"/api/issues/{issue_id}/status", json={"new_status": "IN_PROGRESS"}, headers=officer_headers
    )
    assert progress_response.status_code == 200
    assert progress_response.json()["status"] == "IN_PROGRESS"

    resolve_response = client.post(
        f"/api/issues/{issue_id}/resolve",
        data={"resolution_notes": "Filled the pothole with asphalt."},
        files={"resolution_image": ("fix.jpg", make_test_image_bytes(seed=1), "image/jpeg")},
        headers=officer_headers,
    )
    assert resolve_response.status_code == 200
    assert resolve_response.json()["status"] == "RESOLVED"

    # Citizen disputes the resolution — the issue reopens instead of silently closing.
    verify_response = client.post(f"/api/issues/{issue_id}/verify", json={"verified": False}, headers=citizen_headers)
    assert verify_response.status_code == 200
    assert verify_response.json()["status"] == "REOPENED"

    # Officer can resume work on a reopened issue.
    resume_response = client.post(
        f"/api/issues/{issue_id}/status", json={"new_status": "IN_PROGRESS"}, headers=officer_headers
    )
    assert resume_response.status_code == 200
    assert resume_response.json()["status"] == "IN_PROGRESS"


def test_verified_resolution_closes_the_issue(client, make_user, make_department, auth_headers):
    dept = make_department(name="Roads & Infrastructure")
    citizen = make_user(role=UserRole.CITIZEN)
    officer = make_user(role=UserRole.DEPARTMENT_OFFICER, department_id=dept.id)

    citizen_headers = auth_headers(citizen)
    officer_headers = auth_headers(officer)

    issue_id = _create_issue(client, citizen_headers).json()["id"]
    client.post(f"/api/issues/{issue_id}/status", json={"new_status": "ACKNOWLEDGED"}, headers=officer_headers)
    client.post(f"/api/issues/{issue_id}/status", json={"new_status": "IN_PROGRESS"}, headers=officer_headers)
    client.post(
        f"/api/issues/{issue_id}/resolve",
        data={"resolution_notes": "Fixed."},
        files={"resolution_image": ("fix.jpg", make_test_image_bytes(seed=1), "image/jpeg")},
        headers=officer_headers,
    )

    verify_response = client.post(f"/api/issues/{issue_id}/verify", json={"verified": True}, headers=citizen_headers)
    assert verify_response.status_code == 200
    assert verify_response.json()["status"] == "CLOSED"


def test_cannot_resolve_an_issue_that_is_not_in_progress(client, make_user, make_department, auth_headers):
    dept = make_department(name="Roads & Infrastructure")
    citizen = make_user(role=UserRole.CITIZEN)
    officer = make_user(role=UserRole.DEPARTMENT_OFFICER, department_id=dept.id)

    issue_id = _create_issue(client, auth_headers(citizen)).json()["id"]

    # Issue is only ASSIGNED, not IN_PROGRESS yet — resolving now should be rejected.
    response = client.post(
        f"/api/issues/{issue_id}/resolve",
        data={"resolution_notes": "Trying to resolve too early."},
        files={"resolution_image": ("fix.jpg", make_test_image_bytes(seed=1), "image/jpeg")},
        headers=auth_headers(officer),
    )
    assert response.status_code == 400
