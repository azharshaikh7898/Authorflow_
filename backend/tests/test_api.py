import os

os.environ.update(DATABASE_URL="sqlite:///./test.db", API_KEY="test-key", ANTHROPIC_API_KEY="")

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("langgraph")
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app

H = {"X-API-Key": "test-key"}


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def test_auth_required(client):
    assert client.get("/authors").status_code == 401


def test_full_flow(client):
    author = client.post("/authors", headers=H, json={
        "full_name": "Demo B", "country": "Germany", "language": "de", "genre": "thriller",
        "bio": "word " * 50, "work_url": "https://example.com/w"}).json()
    run = client.post(f"/authors/{author['id']}/run", headers=H).json()
    assert run["score"]["total"] >= 60 and run["draft"]
    draft = client.get("/drafts", headers=H).json()[0]
    assert draft["status"] == "draft"
    ok = client.post(f"/drafts/{draft['id']}/decision", headers=H, json={"approve": True})
    assert ok.json()["status"] == "approved"
    assert client.get("/analytics", headers=H).json()["approved"] == 1
