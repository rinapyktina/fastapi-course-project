def test_register_login_refresh(client, user):
    refresh = user["refresh_token"]
    assert client.post("auth/refresh", json={"refresh_token": refresh}).status_code == 200
    assert (
        client.post(
            "auth/refresh", json={"refresh_token": user["access_token"]}
        ).status_code
        == 401
    )
    client.headers["Authorization"] = "Bearer " + refresh
    assert client.get("users/me").status_code == 401


def test_anonymous(client):
    assert client.get("projects").status_code == 401


def test_wrong_password(client, user):
    assert (
        client.post(
            "auth/login", json={"email": "anna@example.com", "password": "incorrect"}
        ).status_code
        == 401
    )
