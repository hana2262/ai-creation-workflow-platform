def test_register_success(client):
    response = client.post(
        "/api/auth/register",
        json={"username": "alice", "password": "secret123"},
    )

    payload = response.get_json()

    assert response.status_code == 201
    assert payload["success"] is True
    assert payload["data"]["user"]["username"] == "alice"
    assert payload["data"]["access_token"]


def test_register_duplicate_username_returns_400(client):
    client.post("/api/auth/register", json={"username": "alice", "password": "secret123"})

    response = client.post(
        "/api/auth/register",
        json={"username": "alice", "password": "another123"},
    )

    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "Username already exists"


def test_login_success(client):
    client.post("/api/auth/register", json={"username": "alice", "password": "secret123"})

    response = client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "secret123"},
    )

    payload = response.get_json()

    assert response.status_code == 200
    assert payload["success"] is True
    assert payload["data"]["access_token"]


def test_login_invalid_password_returns_401(client):
    client.post("/api/auth/register", json={"username": "alice", "password": "secret123"})

    response = client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "wrong-password"},
    )

    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "Invalid username or password"
