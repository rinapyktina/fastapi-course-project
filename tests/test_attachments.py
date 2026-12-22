import pytest

from app.core.config import settings


def test_upload(client, task, caplog):
    path = f"tasks/{task}/attachments"
    with caplog.at_level("INFO"):
        res = client.post(path, files={"file": ("a.txt", b"hello", "text/plain")})
    assert res.status_code == 201 and "uploaded by" in caplog.text
    assert client.get(path).json()["total"] == 1
    url = "attachments/" + str(res.json()["id"])
    assert client.get(url).content == b"hello"
    assert client.delete(url).status_code == 204
    assert not list(settings.upload_dir.iterdir())


@pytest.mark.parametrize(
    "name,data,status", [("a.exe", b"x", 415), ("a.txt", b"x" * (5 * 1024 * 1024 + 1), 413)]
)
def test_bad_files(client, task, name, data, status):
    assert (
        client.post(
            f"tasks/{task}/attachments", files={"file": (name, data, "text/plain")}
        ).status_code
        == status
    )


def test_private_file(client, task, signin):
    res = client.post(
        f"tasks/{task}/attachments", files={"file": ("a.txt", b"abc", "text/plain")}
    )
    signin("another")
    assert client.get("attachments/" + str(res.json()["id"])).status_code == 403
