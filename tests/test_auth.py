def test_register_success(client):
    res = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "securepass123",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_register_duplicate_email(client):
    payload = {"email": "dupe@example.com", "full_name": "User", "password": "pass123"}
    client.post("/api/auth/register", json=payload)
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 400


def test_login_success(client):
    client.post("/api/auth/register", json={
        "email": "login@example.com",
        "full_name": "Login User",
        "password": "mypassword",
    })
    res = client.post("/api/auth/login", data={
        "username": "login@example.com",
        "password": "mypassword",
    })
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
        "email": "wrong@example.com",
        "full_name": "User",
        "password": "correct",
    })
    res = client.post("/api/auth/login", data={
        "username": "wrong@example.com",
        "password": "incorrect",
    })
    assert res.status_code == 401
