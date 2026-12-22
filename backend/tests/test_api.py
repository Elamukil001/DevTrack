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
    yield TestClient(app)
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
