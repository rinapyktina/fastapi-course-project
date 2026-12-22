def test_task_crud(client, task):
    path = f"tasks/{task}"
    assert client.get(path).json()["tags"] == ["api"]
    res = client.put(path, json={"title": "Updated", "status": "done"})
    assert res.json()["status"] == "done"
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404


def test_validation(client, project):
    assert client.post(f"projects/{project}/tasks", json={"title": " "}).status_code == 422
    assert client.get("tasks?size=101").status_code == 422


def test_filters(client, project, task):
    for title in ("Two", "Three"):
        assert (
            client.post(
                f"projects/{project}/tasks", json={"title": title, "tags": ["api"]}
            ).status_code
            == 201
        )
    data = client.get(
        f"tasks?tag=api&status=todo&project_id={project}&sort_by=id&order=asc&page=2&size=2"
    ).json()
    assert data["pages"] == 2 and data["items"][0]["title"] == "Three"
    assert client.get("tasks?status=done").json()["total"] == 0


def test_error_format(client, user):
    for url, code in (("tasks/999", "not_found"), ("tasks?size=0", "validation_error")):
        error = client.get(url).json()["error"]
        assert error["code"] == code and "details" in error and "message" in error
