import uuid


def _register_payload() -> dict:
    suffix = uuid.uuid4().hex[:8]
    return {
        "username": f"api_{suffix}",
        "email": f"api_{suffix}@example.com",
        "password": "pass1234",
    }


def test_register_returns_token_and_user(client):
    payload = _register_payload()
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["access_token"]
    assert data["user"]["email"] == payload["email"]
    assert data["user"]["username"] == payload["username"]


def test_register_duplicate_email_conflict(client):
    payload = _register_payload()
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201
    second = client.post("/api/auth/register", json=payload)
    assert second.status_code == 409


def test_login_success_and_wrong_password(client):
    payload = _register_payload()
    client.post("/api/auth/register", json=payload)

    ok = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert ok.status_code == 200
    assert ok.json()["access_token"]

    bad = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": "wrong123"},
    )
    assert bad.status_code == 401


def test_me_requires_and_accepts_token(client, auth_client):
    anon = client.get("/api/auth/me")
    assert anon.status_code == 401

    me = auth_client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == auth_client.email
