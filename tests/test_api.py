"""Integration tests for the API routes.

These tests require a running PostgreSQL database.
Run with: docker-compose up postgres redis
Then: uv run pytest tests/test_api.py
"""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Skip if no database available
DB_URL = os.environ.get("DATABASE_URL", "")
SKIP_REASON = "Requires running PostgreSQL (docker-compose up postgres redis)"

FIXTURES = Path(__file__).parent / "fixtures"


def _db_available() -> bool:
    """Check if PostgreSQL is reachable."""
    try:
        from sqlalchemy import create_engine, text

        engine = create_engine(DB_URL or "postgresql://yi:yi_dev@localhost:5432/yield_innovations")
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


@pytest.fixture
def client():
    """Create a test client with database tables set up."""
    from app.db.base import Base
    from app.db.session import engine
    from app.main import app

    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


@pytest.mark.skipif(not _db_available(), reason=SKIP_REASON)
class TestAPIFlow:
    """Full API flow: create session → submit questionnaire → submit soil → run → verify."""

    def test_health(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert data["products_loaded"] > 0

    def test_products_list(self, client):
        r = client.get("/api/products/")
        assert r.status_code == 200
        data = r.json()
        assert data["count"] > 0
        assert len(data["products"]) > 0

    def test_product_detail(self, client):
        r = client.get("/api/products/energiz-bolt")
        assert r.status_code == 200
        data = r.json()
        assert data["slug"] == "energiz-bolt"
        assert "what" in data
        assert "why" in data

    def test_product_not_found(self, client):
        r = client.get("/api/products/nonexistent")
        assert r.status_code == 404

    def test_full_flow(self, client):
        # 1. Create session
        r = client.post("/api/sessions/", json={
            "farmer_name": "John Smith",
            "farm_name": "Smith Family Farms",
        })
        assert r.status_code == 201
        session = r.json()
        session_id = session["id"]
        assert session["status"] == "created"

        # 2. Get session
        r = client.get(f"/api/sessions/{session_id}")
        assert r.status_code == 200
        assert r.json()["farmer_name"] == "John Smith"

        # 3. Submit questionnaire
        q_data = json.loads((FIXTURES / "sample_questionnaire.json").read_text())
        r = client.post(f"/api/sessions/{session_id}/questionnaire", json=q_data)
        assert r.status_code == 201
        assert r.json()["status"] == "ok"

        # 4. Submit soil data
        s_data = json.loads((FIXTURES / "sample_soil.json").read_text())
        r = client.post(f"/api/sessions/{session_id}/soil", json=s_data)
        assert r.status_code == 201
        assert r.json()["status"] == "ok"

        # 5. Run recommendation pipeline
        r = client.post(f"/api/sessions/{session_id}/run")
        assert r.status_code == 200
        run_result = r.json()
        assert run_result["status"] == "completed"
        assert run_result["recommendation_count"] > 0

        # 6. Get recommendation results
        r = client.get(f"/api/sessions/{session_id}/recommendation")
        assert r.status_code == 200
        rec = r.json()
        assert len(rec["recommendations"]) > 0
        assert rec["scoring_confidence"] > 0

        # Verify each recommendation has required fields
        for product in rec["recommendations"]:
            assert product["product_slug"]
            assert product["product_name"]
            assert product["rate"]
            assert product["timing"]
            assert product["confidence"] > 0

        # 7. Check session status updated
        r = client.get(f"/api/sessions/{session_id}")
        assert r.json()["status"] == "completed"

    def test_run_without_questionnaire(self, client):
        r = client.post("/api/sessions/", json={
            "farmer_name": "Test",
            "farm_name": "Test Farm",
        })
        session_id = r.json()["id"]

        r = client.post(f"/api/sessions/{session_id}/run")
        assert r.status_code == 400

    def test_run_without_soil(self, client):
        r = client.post("/api/sessions/", json={
            "farmer_name": "Test",
            "farm_name": "Test Farm",
        })
        session_id = r.json()["id"]

        q_data = json.loads((FIXTURES / "sample_questionnaire.json").read_text())
        client.post(f"/api/sessions/{session_id}/questionnaire", json=q_data)

        r = client.post(f"/api/sessions/{session_id}/run")
        assert r.status_code == 400

    def test_session_not_found(self, client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        r = client.get(f"/api/sessions/{fake_id}")
        assert r.status_code == 404
