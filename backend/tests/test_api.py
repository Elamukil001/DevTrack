import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from database import Base, enable_foreign_keys, get_db
from main import app


@pytest.fixture
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    event.listen(engine, "connect", enable_foreign_keys)
    Base.metadata.create_all(engine)

    def test_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    from auth import attempts
    attempts.clear()
    client = TestClient(app, headers={"X-DevTrack": "1"})
    assert client.post("/auth/signup", json=credentials).status_code == 200
    yield client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.mark.parametrize("path,data,change", [
    ("projects", {"name": "Web"}, {"name": "API"}),
    ("tasks", {"title": "Ship", "project_id": 1}, {"status": "Done"}),
    ("learning", {"technology": "SQL", "topic": "Joins", "hours": 2, "progress": 5}, {"progress": 50}),
    ("snippets", {"title": "List", "language": "Python", "code": "  pass"}, {"code": "print(1)"}),
])
def test_crud(client, path, data, change):
    if path == "tasks":
        client.post("/projects", json={"name": "App"})
    url = "/" + path
    result = client.post(url, json=data)
    assert result.status_code == 201
    assert client.get(url).json() == [result.json()]
    item = url + "/1"
    assert client.put(item, json=data | change).status_code == 200
    saved = client.get(item).json()
    assert change.items() <= saved.items()
    if path == "tasks":
        assert saved["completed_on"]
        assert client.delete("/projects/1").status_code == 409
    assert client.delete(item).status_code == 204
    assert client.get(item).status_code == 404


@pytest.mark.parametrize("path,data", [
    ("projects", {"name": " "}),
    ("tasks", {"title": "Unknown project", "project_id": 99}),
    ("tasks", {"title": "Task", "project_id": 1, "priority": "X"}),
    ("learning", {"technology": "SQL", "topic": "Joins", "hours": 2, "progress": 101}),
    ("snippets", {"title": "Test", "language": "JS", "code": " "}),
])
def test_invalid(client, path, data):
    assert client.post("/" + path, json=data).status_code == 422


def test_move_and_reopen(client):
    for name in ["Web", "API"]:
        client.post("/projects", json={"name": name})
    data = {"title": "Review", "project_id": 1, "status": "Done", "priority": "High"}
    assert client.post("/tasks", json=data).json()["completed_on"]
    data.update(project_id=2, priority="Low", status="In progress", deadline="2027-03-14")
    assert client.put("/tasks/1", json=data).status_code == 200
    task = client.get("/tasks/1").json()
    assert task["completed_on"] is None
    assert data.items() <= task.items()
    assert client.delete("/projects/1").status_code == 204
    assert client.delete("/projects/2").status_code == 409


def test_preserve_snippet_indentation(client):
    data = {"language": "Python", "title": "Block", "code": "    pass\n"}
    client.post("/snippets", json=data)
    assert client.get("/snippets/1").json()["code"] == data["code"]


@pytest.mark.parametrize("progress", [0, 100])
def test_progress_limits(client, progress):
    data = {"technology": "React", "topic": "Hooks", "hours": 1.25, "progress": progress}
    result = client.post("/learning", json=data)
    assert result.status_code == 201
    assert data.items() <= result.json().items()


credentials = {"email": "one@example.org", "password": "test-only-password"}


def test_isolation(client):
    other = TestClient(app, headers={"X-DevTrack": "1"})
    guest = TestClient(app, headers={"X-DevTrack": "1"})
    assert other.post("/auth/signup", json=credentials | {"email": "two@example.org"}).is_success
    for path, payload in [
        ("/projects", {"name": "Private"}),
        ("/tasks", {"title": "Private", "project_id": 1}),
        ("/snippets", {"title": "Private", "language": "SQL", "code": "SELECT 1"}),
        ("/learning", {"topic": "Private", "technology": "SQL", "hours": 1, "progress": 5}),
    ]:
        assert client.post(path, json=payload).status_code == 201
        assert other.get(path).json() == []
        assert other.get(path + "/1").status_code == 404
        assert other.put(path + "/1", json=payload).status_code == 404
        assert other.delete(path + "/1").status_code == 404
        assert guest.post(path, json=payload).status_code == 401
        assert "Private" not in guest.get(path).text
    task = {"title": "Move", "project_id": 1}
    assert other.post("/tasks", json=task).status_code == 422
    other.post("/projects", json={"name": "Second"})
    assert other.post("/tasks", json=task | {"project_id": 2}).is_success
    assert other.put("/tasks/2", json=task).status_code == 422


def test_session(client):
    old = client.cookies.get("devtrack")
    assert client.post("/auth/logout").is_success
    client.cookies.set("devtrack", old)
    assert client.get("/projects").status_code == 401
    client.cookies.clear()
    assert client.post("/auth/login", json=credentials).is_success
    client.headers.pop("X-DevTrack")
    assert client.delete("/projects/1").status_code == 403


def test_limit(client):
    for _ in range(5):
        assert client.post("/auth/login", json=credentials | {"password": "incorrect-password"}).status_code == 401
    assert client.post("/auth/login", json=credentials).status_code == 429


def test_password_and_expiry(client):
    from models import Login, User
    from sqlalchemy import select
    dependency = app.dependency_overrides[get_db]()
    db = next(dependency)
    try:
        assert db.scalar(select(User.password_hash)).startswith("$argon2id$")
        session = db.scalar(select(Login))
        assert session.digest != client.cookies.get("devtrack")
        session.expires = 1
        db.commit()
    finally:
        dependency.close()
    assert client.post("/projects", json={"name": "Denied"}).status_code == 401
