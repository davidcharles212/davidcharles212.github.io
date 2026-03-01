"""Tests for the unified scan API."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.models import Base, ForumAccount, RefreshJob
from app.routes.unified_scan import router

# In-memory SQLite for tests — use StaticPool so all connections share state
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture()
def db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


class TestStartScan:
    def test_start_all_sources(self, client):
        resp = client.post("/scan/start", json={"source": "all"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "started"
        assert len(data["job_ids"]) == 3
        assert data["sources"] == ["reddit", "forums", "external"]

    def test_start_reddit_scan(self, client):
        resp = client.post("/scan/start", json={"source": "reddit", "max_items": 100})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "started"
        assert data["source"] == "reddit"
        assert "job_id" in data

    def test_start_reddit_with_seeds(self, client):
        resp = client.post(
            "/scan/start",
            json={"source": "reddit", "targets": ["sub1", "sub2"]},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["source"] == "reddit"

    def test_start_forums_no_accounts(self, client):
        """Forums scan with 0 active accounts should return an error."""
        resp = client.post("/scan/start", json={"source": "forums"})
        assert resp.status_code == 400
        assert "No active forum accounts" in resp.text

    def test_start_forums_with_accounts(self, client, db):
        """Forums scan with active accounts should succeed."""
        account = ForumAccount(
            platform="socialmediagirls",
            username="testuser",
            status="active",
        )
        db.add(account)
        db.commit()

        resp = client.post("/scan/start", json={"source": "forums"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["source"] == "forums"

    def test_start_external_scan(self, client):
        resp = client.post("/scan/start", json={"source": "external"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["source"] == "external"

    def test_start_external_with_urls(self, client):
        resp = client.post(
            "/scan/start",
            json={"source": "external", "targets": ["https://example.com/creator1"]},
        )
        assert resp.status_code == 200

    def test_unknown_source(self, client):
        resp = client.post("/scan/start", json={"source": "invalid"})
        assert resp.status_code == 400
        assert "Unknown source" in resp.text

    def test_default_source_is_all(self, client):
        resp = client.post("/scan/start", json={})
        assert resp.status_code == 200
        data = resp.json()
        assert data["sources"] == ["reddit", "forums", "external"]


class TestScanStatus:
    def test_empty_status(self, client):
        resp = client.get("/scan/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["running"] == []
        assert data["recent"] == []

    def test_status_shows_running_jobs(self, client, db):
        from datetime import datetime

        job = RefreshJob(
            job_type="reddit_scan",
            status="running",
            processed_items=42,
            total_items=100,
            started_at=datetime.utcnow(),
        )
        db.add(job)
        db.commit()

        resp = client.get("/scan/status")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["running"]) == 1
        assert data["running"][0]["job_type"] == "reddit_scan"
        assert data["running"][0]["processed_items"] == 42

    def test_status_shows_completed_jobs(self, client, db):
        from datetime import datetime

        job = RefreshJob(
            job_type="forum_scan",
            status="completed",
            processed_items=200,
            started_at=datetime.utcnow(),
        )
        db.add(job)
        db.commit()

        resp = client.get("/scan/status")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["recent"]) == 1
        assert data["recent"][0]["job_type"] == "forum_scan"


class TestSourceHealth:
    def test_health_no_accounts(self, client):
        resp = client.get("/scan/sources")
        assert resp.status_code == 200
        data = resp.json()
        assert data["reddit"]["status"] == "available"
        assert data["external"]["status"] == "available"
        assert data["forums"] == {}

    def test_health_with_forum_accounts(self, client, db):
        db.add(ForumAccount(platform="socialmediagirls", username="u1", status="active"))
        db.add(ForumAccount(platform="socialmediagirls", username="u2", status="banned"))
        db.add(ForumAccount(platform="simpcity", username="u3", status="active"))
        db.commit()

        resp = client.get("/scan/sources")
        assert resp.status_code == 200
        data = resp.json()
        assert data["forums"]["socialmediagirls"]["total"] == 2
        assert data["forums"]["socialmediagirls"]["active"] == 1
        assert data["forums"]["simpcity"]["total"] == 1
        assert data["forums"]["simpcity"]["active"] == 1
