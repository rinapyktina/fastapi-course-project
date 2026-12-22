def test_comments(client, task):
    path = f"tasks/{task}/comments"
    assert client.post(path, json={"text": "OK"}).status_code == 201
    assert client.get(path).json()["items"][0]["text"] == "OK"
