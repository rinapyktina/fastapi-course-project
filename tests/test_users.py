def test_profile(client, user):
    assert client.get("users/me").json()["role"] == "user"
    assert client.put("users/me", json={"name": "Ann"}).json()["name"] == "Ann"
    assert client.put("users/me", json={"name": "Ann", "role": "admin"}).status_code == 422
