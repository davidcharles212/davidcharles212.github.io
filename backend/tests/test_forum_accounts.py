import io
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models.forum_account import ForumAccount

# ---------------------------------------------------------------------------
# Test database setup
# ---------------------------------------------------------------------------

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_forum_accounts.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ---------------------------------------------------------------------------
# Single import tests
# ---------------------------------------------------------------------------


class TestSingleImport:
    def test_import_single_account(self):
        resp = client.post(
            "/api/forum-accounts/import",
            json={
                "platform": "simpcity",
                "username": "testuser1",
                "cookies": {"xf_user": "abc123"},
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "created"
        assert "id" in data

    def test_import_single_invalid_platform(self):
        resp = client.post(
            "/api/forum-accounts/import",
            json={
                "platform": "badplatform",
                "username": "testuser1",
                "cookies": {"xf_user": "abc123"},
            },
        )
        assert resp.status_code == 400

    def test_import_single_missing_cookie(self):
        resp = client.post(
            "/api/forum-accounts/import",
            json={
                "platform": "simpcity",
                "username": "testuser1",
                "cookies": {},
            },
        )
        assert resp.status_code == 400

    def test_import_single_updates_existing(self):
        # First import
        resp1 = client.post(
            "/api/forum-accounts/import",
            json={
                "platform": "simpcity",
                "username": "testuser1",
                "cookies": {"xf_user": "abc123"},
            },
        )
        assert resp1.json()["status"] == "created"
        account_id = resp1.json()["id"]

        # Second import with same username/platform
        resp2 = client.post(
            "/api/forum-accounts/import",
            json={
                "platform": "simpcity",
                "username": "testuser1",
                "cookies": {"xf_user": "updated_cookie"},
            },
        )
        assert resp2.json()["status"] == "updated"
        assert resp2.json()["id"] == account_id


# ---------------------------------------------------------------------------
# Bulk import tests
# ---------------------------------------------------------------------------


class TestBulkImport:
    def test_bulk_import_multiple_accounts(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "user1",
                        "cookies": {"xf_user": "cookie1"},
                    },
                    {
                        "platform": "nudostar",
                        "username": "user2",
                        "cookies": {"xf_user": "cookie2"},
                    },
                    {
                        "platform": "socialmediagirls",
                        "username": "user3",
                        "cookies": {"xf_user": "cookie3"},
                    },
                ]
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert data["created"] == 3
        assert data["updated"] == 0
        assert data["errors"] == 0

    def test_bulk_import_with_invalid_platform(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "user1",
                        "cookies": {"xf_user": "cookie1"},
                    },
                    {
                        "platform": "badplatform",
                        "username": "user2",
                        "cookies": {"xf_user": "cookie2"},
                    },
                ]
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["created"] == 1
        assert data["errors"] == 1
        error_result = [r for r in data["results"] if r["status"] == "error"][0]
        assert error_result["username"] == "user2"

    def test_bulk_import_with_missing_cookie(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "user1",
                        "cookies": {},
                    },
                ]
            },
        )
        data = resp.json()
        assert data["errors"] == 1
        assert data["results"][0]["error"] == "Missing xf_user cookie"

    def test_bulk_import_updates_duplicates(self):
        # First import
        client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "user1",
                        "cookies": {"xf_user": "old_cookie"},
                    },
                ]
            },
        )

        # Second import with same username
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "user1",
                        "cookies": {"xf_user": "new_cookie"},
                    },
                ]
            },
        )
        data = resp.json()
        assert data["updated"] == 1
        assert data["created"] == 0

    def test_bulk_import_smg_alias(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={
                "accounts": [
                    {
                        "platform": "smg",
                        "username": "user1",
                        "cookies": {"xf_user": "cookie1"},
                    },
                ]
            },
        )
        data = resp.json()
        assert data["created"] == 1
        assert data["results"][0]["platform"] == "socialmediagirls"

    def test_bulk_import_empty_list(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk",
            json={"accounts": []},
        )
        data = resp.json()
        assert data["total"] == 0
        assert data["created"] == 0


# ---------------------------------------------------------------------------
# File import tests
# ---------------------------------------------------------------------------


class TestFileImport:
    def test_import_json_file(self):
        accounts = [
            {
                "platform": "simpcity",
                "username": "fileuser1",
                "cookies": {"xf_user": "filecookie1"},
            },
            {
                "platform": "nudostar",
                "username": "fileuser2",
                "cookies": {"xf_user": "filecookie2"},
            },
        ]
        file_content = json.dumps(accounts).encode("utf-8")

        resp = client.post(
            "/api/forum-accounts/import-file",
            files={"file": ("accounts.json", io.BytesIO(file_content), "application/json")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 2
        assert data["created"] == 2

    def test_import_csv_file(self):
        csv_content = (
            "platform,username,password,email,xf_user,xf_csrf,xf_session\n"
            "simpcity,csvuser1,pass1,email1@test.com,cookie1,csrf1,sess1\n"
            "nudostar,csvuser2,pass2,email2@test.com,cookie2,csrf2,sess2\n"
        )

        resp = client.post(
            "/api/forum-accounts/import-file",
            files={"file": ("accounts.csv", io.BytesIO(csv_content.encode()), "text/csv")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 2
        assert data["created"] == 2

    def test_import_invalid_file_type(self):
        resp = client.post(
            "/api/forum-accounts/import-file",
            files={"file": ("accounts.txt", io.BytesIO(b"hello"), "text/plain")},
        )
        assert resp.status_code == 400

    def test_import_invalid_json_file(self):
        resp = client.post(
            "/api/forum-accounts/import-file",
            files={"file": ("accounts.json", io.BytesIO(b"not json"), "application/json")},
        )
        assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Verified bulk import tests
# ---------------------------------------------------------------------------


class TestBulkImportVerified:
    def test_verified_import_creates_unverified(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk-verified",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "vuser1",
                        "cookies": {"xf_user": "vcookie1"},
                    },
                ]
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["pending_verification"] == 1
        assert data["results"][0]["status"] == "pending_verification"
        assert "message" in data

    def test_verified_import_with_errors(self):
        resp = client.post(
            "/api/forum-accounts/import-bulk-verified",
            json={
                "accounts": [
                    {
                        "platform": "simpcity",
                        "username": "vuser1",
                        "cookies": {"xf_user": "vcookie1"},
                    },
                    {
                        "platform": "badplatform",
                        "username": "vuser2",
                        "cookies": {"xf_user": "vcookie2"},
                    },
                ]
            },
        )
        data = resp.json()
        assert data["pending_verification"] == 1
        assert data["errors"] == 1
