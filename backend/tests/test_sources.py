import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from app import sources
from app.db import Base, engine
from app.main import app

H = {"X-API-Key": "test-key"}
PAYLOAD = {"results": {"bindings": [
    {"a": {"value": "http://www.wikidata.org/entity/Q1"}, "aLabel": {"value": "Test Writer"},
     "aDescription": {"value": "novelist"}, "genre": {"value": "fantasy literature"}},
    {"a": {"value": "http://www.wikidata.org/entity/Q2"}, "aLabel": {"value": "Q2"}},
]}}


def test_parse_maps_fields_and_skips_unnamed():
    [author] = sources.parse(PAYLOAD, "France")
    assert author["language"] == "fr" and author["genre"] == "fantasy"
    assert author["profile_url"].endswith("/Q1")


def test_import_does_not_duplicate(monkeypatch):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    monkeypatch.setattr(sources, "search_wikidata", lambda c, n: sources.parse(PAYLOAD, c))
    client = TestClient(app)
    body = {"country": "Germany"}
    assert client.post("/discovery/wikidata", headers=H, json=body).json()["created"] == 1
    assert client.post("/discovery/wikidata", headers=H, json=body).json()["created"] == 0


def test_reddit_messages_are_accepted():
    res = TestClient(app).post("/community/messages", headers=H, json={
        "external_user": "r1", "text": "I need a refund", "channel": "reddit"})
    assert res.json()["needs_human"]
