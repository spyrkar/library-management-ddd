def test_register_returns_token_and_member(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "SecurePass123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["access_token"]
    assert body["member"]["email"] == "alice@example.com"
    assert body["member"]["role"] == "MEMBER"


def test_duplicate_email_registration_rejected(client):
    payload = {"name": "Alice", "email": "alice@example.com", "password": "SecurePass123"}
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_success(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Bob", "email": "bob@example.com", "password": "SecurePass123"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "bob@example.com", "password": "SecurePass123"}
    )
    assert resp.status_code == 200
    assert resp.json()["access_token"]


def test_login_wrong_password_rejected(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Bob", "email": "bob@example.com", "password": "SecurePass123"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "bob@example.com", "password": "WrongPassword"}
    )
    assert resp.status_code == 401


def test_protected_endpoint_requires_token(client):
    resp = client.get("/api/v1/members/me")
    assert resp.status_code == 401
