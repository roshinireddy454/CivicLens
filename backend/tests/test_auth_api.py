def test_register_then_login(client):
    register_response = client.post(
        "/api/auth/register",
        json={"name": "Jane Citizen", "email": "jane@example.com", "password": "SecurePass123"},
    )
    assert register_response.status_code == 201
    assert register_response.json()["user"]["role"] == "CITIZEN"

    login_response = client.post("/api/auth/login", json={"email": "jane@example.com", "password": "SecurePass123"})
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_login_with_wrong_password_is_rejected(client):
    client.post(
        "/api/auth/register",
        json={"name": "Jane Citizen", "email": "jane2@example.com", "password": "SecurePass123"},
    )
    response = client.post("/api/auth/login", json={"email": "jane2@example.com", "password": "WrongPassword"})
    assert response.status_code == 401


def test_duplicate_email_registration_is_rejected(client):
    payload = {"name": "Jane Citizen", "email": "jane3@example.com", "password": "SecurePass123"}
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201
    second = client.post("/api/auth/register", json=payload)
    assert second.status_code == 409


def test_unauthenticated_request_to_protected_route_is_rejected(client):
    response = client.get("/api/issues")
    assert response.status_code in (401, 403)


def test_response_never_leaks_password_hash(client):
    response = client.post(
        "/api/auth/register",
        json={"name": "Jane Citizen", "email": "jane4@example.com", "password": "SecurePass123"},
    )
    body = response.json()
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]
