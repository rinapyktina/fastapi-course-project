"""Exercise the API across a Compose restart in an isolated CI project."""

import json
import os
import secrets
import subprocess
from urllib.request import Request, urlopen


def request(path, data=None, token=None):
    req = Request("http://127.0.0.1:8000/api/v1/" + path)
    if data is not None:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(data).encode()
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urlopen(req, timeout=15) as response:
        return json.load(response)


def main():
    if os.getenv("GITHUB_ACTIONS") != "true":
        raise SystemExit("Run only in the isolated CI environment")
    login = {
        "email": f"ci-{secrets.token_hex(8)}@example.com",
        "password": secrets.token_urlsafe(24),
    }
    request("auth/register", dict(login, name="CI"))
    token = request("auth/login", login)["access_token"]
    project = request("projects", {"name": "Persistence check"}, token)
    print("Created project", project["id"], flush=True)
    subprocess.run(["docker", "compose", "down"], check=True)
    subprocess.run(
        ["docker", "compose", "up", "-d", "--wait", "--wait-timeout", "150"],
        check=True,
    )
    token = request("auth/login", login)["access_token"]
    saved = request(f"projects/{project['id']}", token=token)
    if (saved["id"], saved["name"]) != (project["id"], project["name"]):
        raise RuntimeError("Project changed after restart")
    print("Verified project after restart", saved["id"])


if __name__ == "__main__":
    main()
