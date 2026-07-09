def test_signup_then_login_flow(client):
    signup_resp = client.post("/api/v1/auth/signup", json={
        "email": "intern@docusense.ai",
        "password": "StrongPass1",
        "full_name": "Test Intern",
    })
    assert signup_resp.status_code == 201
    body = signup_resp.json()
    assert body["email"] == "intern@docusense.ai"
    assert body["role"] == "analyst"
    assert body["is_email_verified"] is False

    login_resp = client.post("/api/v1/auth/login", json={
        "email": "intern@docusense.ai",
        "password": "StrongPass1",
    })
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens


def test_duplicate_signup_returns_409(client):
    payload = {"email": "dup@docusense.ai", "password": "StrongPass1", "full_name": "Dup User"}
    client.post("/api/v1/auth/signup", json=payload)
    second = client.post("/api/v1/auth/signup", json=payload)
    assert second.status_code == 409


def test_login_with_wrong_password_returns_401(client):
    client.post("/api/v1/auth/signup", json={
        "email": "wrongpass@docusense.ai", "password": "StrongPass1", "full_name": "User",
    })
    resp = client.post("/api/v1/auth/login", json={
        "email": "wrongpass@docusense.ai", "password": "WrongOne1",
    })
    assert resp.status_code == 401


def test_me_requires_bearer_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code in (401, 403)  # 403 if no Authorization header at all (HTTPBearer default)


def test_refresh_token_rotation(client):
    client.post("/api/v1/auth/signup", json={
        "email": "rotate@docusense.ai", "password": "StrongPass1", "full_name": "User",
    })
    login = client.post("/api/v1/auth/login", json={
        "email": "rotate@docusense.ai", "password": "StrongPass1",
    }).json()

    refreshed = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert refreshed.status_code == 200

    # Reusing the same (now-revoked) refresh token must fail — proves rotation works.
    reused = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert reused.status_code == 401
