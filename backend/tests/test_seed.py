import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from app import seed
from app.db import Base, engine
from app.main import app


def test_seed_fills_dashboard_and_is_repeatable():
    Base.metadata.drop_all(engine)
    seed.main()
    seed.main()
    data = TestClient(app).get("/analytics", headers={"X-API-Key": "test-key"}).json()
    assert data["authors"] == 32
    assert data["funnel"]["contacted"] > 0 and data["onboarded"] > 0
