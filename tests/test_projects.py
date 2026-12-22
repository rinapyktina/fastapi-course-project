def test_project_crud(client, project):
    path = f"projects/{project}"
    assert client.get("projects").json()["total"] == 1
    assert client.get(path).json()["id"] == project
    assert client.put(path, json={"name": "Lab"}).json()["name"] == "Lab"
    assert client.delete(path).status_code == 204


def test_forbidden(client, project, signin):
    signin("other")
    assert client.get(f"projects/{project}").status_code == 403
    assert client.get("projects").json()["total"] == 0


def test_member(client, project, user, signin):
    other = signin("other")
    uid = client.get("users/me").json()["id"]
    client.headers["Authorization"] = "Bearer " + user["access_token"]
    assert client.put(f"projects/{project}/members/{uid}").status_code == 204
    client.headers["Authorization"] = "Bearer " + other["access_token"]
    assert (
        client.post(f"projects/{project}/tasks", json={"title": "Task"}).status_code == 201
    )
    assert client.delete(f"projects/{project}").status_code == 403
