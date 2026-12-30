import pytest

pytest.importorskip("fastapi")
pytest.importorskip("langgraph")
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app

H = {"X-API-Key": "test-key"}
CSV = ("full_name,country,language,genre,bio,work_url\n"
       "Demo C,India,en,romance,A fictional writer,https://example.com/w\n"
       "X,India,zz,romance,,\n")


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def test_import_export_and_detail(client):
    result = client.post("/authors/import", headers=H, json={"content": CSV}).json()
    assert result["created"] == 1 and len(result["errors"]) == 1
    again = client.post("/authors/import", headers=H, json={"content": CSV}).json()
    assert again["duplicates"] == 1
    assert "Demo C" in client.get("/authors/export.csv", headers=H).text
    assert client.get("/authors/1", headers=H).json()["author"]["full_name"] == "Demo C"


def test_send_needs_approval_and_is_never_repeated(client):
    client.post("/authors/import", headers=H, json={"content": CSV})
    client.post("/authors/1/run", headers=H)
    to = {"to_email": "writer@example.com"}
    assert client.post("/drafts/1/send", headers=H, json=to).status_code == 409
    client.post("/drafts/1/decision", headers=H, json={"approve": True})
    assert client.post("/drafts/1/send", headers=H, json=to).json()["mode"] == "mock"
    assert client.post("/drafts/1/send", headers=H, json=to).status_code == 409
    first = client.post("/automations/run?days=0", headers=H).json()
    second = client.post("/automations/run?days=0", headers=H).json()
    assert first["follow_ups"] == 1 and second["follow_ups"] == 0


def test_viewer_is_read_only(client):
    key = client.post("/users", headers=H, json={"email": "v@example.com"}).json()["api_key"]
    viewer = {"X-API-Key": key}
    assert client.get("/analytics", headers=viewer).status_code == 200
    assert client.post("/automations/run", headers=viewer).status_code == 403


def test_community_handoff(client):
    data = client.post("/community/messages", headers=H,
                       json={"external_user": "u1", "text": "I need a refund"}).json()
    assert data["needs_human"] and not data["auto_replied"]
    client.post("/community/conversations/1/reply", headers=H, json={"text": "Checking"})
    assert client.get("/community/conversations", headers=H).json()[0]["status"] == "answered"
