import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import settings
from app.db.session import foreign_keys, get_session
from app.main import app
from app.models import Base


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_dir", tmp_path / "uploads")
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    event.listen(engine.sync_engine, "connect", foreign_keys)
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def override():
        async with sessions() as db:
            yield db

    async def setup():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    app.dependency_overrides[get_session] = override
    with TestClient(app, base_url="http://testserver/api/v1/") as c:
        c.portal.call(setup)
        yield c
        c.portal.call(engine.dispose)
    app.dependency_overrides.clear()


@pytest.fixture
def signin(client):
    def login(name="anna"):
        data = {"email": name + "@example.com", "password": "testing-only"}
        res = client.post("auth/register", json=dict(data, name=name))
        assert res.status_code == 201 and "password_hash" not in res.json()
        res = client.post("auth/login", json=data)
        assert res.status_code == 200
        client.headers["Authorization"] = "Bearer " + res.json()["access_token"]
        return res.json()

    return login


@pytest.fixture
def user(signin):
    return signin()


@pytest.fixture
def project(client, user):
    r = client.post("projects", json={"name": "Course"})
    assert r.status_code == 201
    return r.json()["id"]


@pytest.fixture
def task(client, project):
    r = client.post(f"projects/{project}/tasks", json={"title": "Test", "tags": ["api"]})
    assert r.status_code == 201
    return r.json()["id"]
