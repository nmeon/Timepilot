import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_timepilot.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["app"] == "TimePilot"


def test_create_project():
    response = client.post("/projects/", json={"name": "Mon Projet", "description": "Test"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Mon Projet"
    assert data["id"] is not None


def test_create_duplicate_project():
    client.post("/projects/", json={"name": "Doublon"})
    response = client.post("/projects/", json={"name": "Doublon"})
    assert response.status_code == 409


def test_list_projects():
    client.post("/projects/", json={"name": "P1"})
    client.post("/projects/", json={"name": "P2"})
    response = client.get("/projects/")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_start_and_stop_session():
    project = client.post("/projects/", json={"name": "Projet X"}).json()
    session = client.post("/sessions/start", json={"project_id": project["id"]}).json()
    assert session["ended_at"] is None

    stopped = client.post(f"/sessions/{session['id']}/stop", json={}).json()
    assert stopped["ended_at"] is not None
    assert stopped["duration_seconds"] >= 0


def test_stop_already_stopped_session():
    project = client.post("/projects/", json={"name": "Projet Y"}).json()
    session = client.post("/sessions/start", json={"project_id": project["id"]}).json()
    client.post(f"/sessions/{session['id']}/stop", json={})
    response = client.post(f"/sessions/{session['id']}/stop", json={})
    assert response.status_code == 409


def test_project_summary():
    project = client.post("/projects/", json={"name": "Projet Z"}).json()
    session = client.post("/sessions/start", json={"project_id": project["id"]}).json()
    client.post(f"/sessions/{session['id']}/stop", json={})

    response = client.get(f"/projects/{project['id']}/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["session_count"] == 1
    assert data["total_seconds"] >= 0


def test_delete_project():
    project = client.post("/projects/", json={"name": "A supprimer"}).json()
    response = client.delete(f"/projects/{project['id']}")
    assert response.status_code == 204
    assert client.get(f"/projects/{project['id']}").status_code == 404
