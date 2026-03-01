import csv
import io
import json
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db, get_session_factory
from app.models.forum_account import ForumAccount
from app.services.forum_scraper import ForumScraper, normalize_platform

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/forum-accounts", tags=["forum-accounts"])


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------


class CookieImportRequest(BaseModel):
    platform: str
    username: str
    password: Optional[str] = ""
    email: Optional[str] = ""
    cookies: dict


class BulkCookieImportRequest(BaseModel):
    accounts: list[CookieImportRequest]


# ---------------------------------------------------------------------------
# Single import (existing endpoint kept for backwards compat)
# ---------------------------------------------------------------------------


@router.post("/import")
def import_account(
    req: CookieImportRequest,
    db: Session = Depends(get_db),
):
    """Import a single forum account with pre-existing cookies."""
    try:
        platform = normalize_platform(req.platform)
    except ValueError:
        raise HTTPException(400, f"Invalid platform: {req.platform}")

    if not req.cookies.get("xf_user"):
        raise HTTPException(400, "Missing xf_user cookie")

    existing = (
        db.query(ForumAccount)
        .filter(
            ForumAccount.platform == platform,
            ForumAccount.username == req.username,
        )
        .first()
    )

    if existing:
        existing.cookies_json = json.dumps(req.cookies)
        existing.cookies_expires_at = datetime.utcnow() + timedelta(days=30)
        existing.status = "active"
        existing.updated_at = datetime.utcnow()
        db.commit()
        return {"status": "updated", "id": existing.id}

    new_account = ForumAccount(
        platform=platform,
        username=req.username,
        password=req.password or "",
        email=req.email or "",
        cookies_json=json.dumps(req.cookies),
        cookies_expires_at=datetime.utcnow() + timedelta(days=30),
        status="active",
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return {"status": "created", "id": new_account.id}


# ---------------------------------------------------------------------------
# Bulk JSON import
# ---------------------------------------------------------------------------


@router.post("/import-bulk")
def import_accounts_bulk(
    req: BulkCookieImportRequest,
    db: Session = Depends(get_db),
):
    """
    Import multiple forum accounts with pre-existing cookies.

    Accepts array of accounts, each with platform, username, and cookies.
    Returns success/failure status for each account.
    """
    results = []

    for acct in req.accounts:
        try:
            platform = normalize_platform(acct.platform)
        except ValueError:
            results.append(
                {
                    "username": acct.username,
                    "platform": acct.platform,
                    "status": "error",
                    "error": "Invalid platform",
                }
            )
            continue

        if not acct.cookies.get("xf_user"):
            results.append(
                {
                    "username": acct.username,
                    "platform": platform,
                    "status": "error",
                    "error": "Missing xf_user cookie",
                }
            )
            continue

        # Check for duplicate
        existing = (
            db.query(ForumAccount)
            .filter(
                ForumAccount.platform == platform,
                ForumAccount.username == acct.username,
            )
            .first()
        )

        if existing:
            existing.cookies_json = json.dumps(acct.cookies)
            existing.cookies_expires_at = datetime.utcnow() + timedelta(days=30)
            existing.status = "active"
            existing.updated_at = datetime.utcnow()
            results.append(
                {
                    "username": acct.username,
                    "platform": platform,
                    "status": "updated",
                    "id": existing.id,
                }
            )
            continue

        # Create new account
        new_account = ForumAccount(
            platform=platform,
            username=acct.username,
            password=acct.password or "",
            email=acct.email or "",
            cookies_json=json.dumps(acct.cookies),
            cookies_expires_at=datetime.utcnow() + timedelta(days=30),
            status="active",
        )
        db.add(new_account)
        db.flush()

        results.append(
            {
                "username": acct.username,
                "platform": platform,
                "status": "created",
                "id": new_account.id,
            }
        )

    db.commit()

    created = len([r for r in results if r["status"] == "created"])
    updated = len([r for r in results if r["status"] == "updated"])
    errors = len([r for r in results if r["status"] == "error"])

    return {
        "total": len(req.accounts),
        "created": created,
        "updated": updated,
        "errors": errors,
        "results": results,
    }


# ---------------------------------------------------------------------------
# CSV / JSON file import
# ---------------------------------------------------------------------------


@router.post("/import-file")
async def import_accounts_from_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Import accounts from CSV or JSON file.

    CSV format: platform,username,password,email,xf_user,xf_csrf,xf_session
    JSON format: [{"platform": "...", "username": "...", "cookies": {...}}, ...]
    """
    content = await file.read()
    content_str = content.decode("utf-8")

    accounts: list[CookieImportRequest] = []

    if file.filename and file.filename.endswith(".json"):
        try:
            data = json.loads(content_str)
        except json.JSONDecodeError as exc:
            raise HTTPException(400, f"Invalid JSON: {exc}")

        for item in data:
            accounts.append(
                CookieImportRequest(
                    platform=item.get("platform", ""),
                    username=item.get("username", ""),
                    password=item.get("password", ""),
                    email=item.get("email", ""),
                    cookies=item.get("cookies", {}),
                )
            )

    elif file.filename and file.filename.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(content_str))
        for row in reader:
            cookies: dict[str, str] = {}
            if row.get("xf_user"):
                cookies["xf_user"] = row["xf_user"]
            if row.get("xf_csrf"):
                cookies["xf_csrf"] = row["xf_csrf"]
            if row.get("xf_session"):
                cookies["xf_session"] = row["xf_session"]

            accounts.append(
                CookieImportRequest(
                    platform=row.get("platform", ""),
                    username=row.get("username", ""),
                    password=row.get("password", ""),
                    email=row.get("email", ""),
                    cookies=cookies,
                )
            )
    else:
        raise HTTPException(400, "File must be .json or .csv")

    # Reuse bulk import logic
    return import_accounts_bulk(
        BulkCookieImportRequest(accounts=accounts), db
    )


# ---------------------------------------------------------------------------
# Bulk import with background verification
# ---------------------------------------------------------------------------


@router.post("/import-bulk-verified")
def import_accounts_bulk_verified(
    req: BulkCookieImportRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Import accounts and verify each one works before marking active.
    Verification runs in background.
    """
    results = []
    account_ids: list[int] = []

    for acct in req.accounts:
        try:
            platform = normalize_platform(acct.platform)
        except ValueError:
            results.append(
                {"username": acct.username, "status": "error", "error": "Invalid platform"}
            )
            continue

        if not acct.cookies.get("xf_user"):
            results.append(
                {"username": acct.username, "status": "error", "error": "Missing xf_user"}
            )
            continue

        existing = (
            db.query(ForumAccount)
            .filter(
                ForumAccount.platform == platform,
                ForumAccount.username == acct.username,
            )
            .first()
        )

        if existing:
            existing.cookies_json = json.dumps(acct.cookies)
            existing.status = "unverified"
            existing.updated_at = datetime.utcnow()
            account_ids.append(existing.id)
            results.append(
                {
                    "username": acct.username,
                    "status": "pending_verification",
                    "id": existing.id,
                }
            )
        else:
            new_account = ForumAccount(
                platform=platform,
                username=acct.username,
                password=acct.password or "",
                email=acct.email or "",
                cookies_json=json.dumps(acct.cookies),
                status="unverified",
            )
            db.add(new_account)
            db.flush()
            account_ids.append(new_account.id)
            results.append(
                {
                    "username": acct.username,
                    "status": "pending_verification",
                    "id": new_account.id,
                }
            )

    db.commit()

    # Queue background verification
    background_tasks.add_task(_verify_accounts_background, account_ids)

    return {
        "total": len(req.accounts),
        "pending_verification": len(account_ids),
        "errors": len(req.accounts) - len(account_ids),
        "results": results,
        "message": "Accounts imported. Verification running in background.",
    }


def _verify_accounts_background(account_ids: list[int]):
    """Background task to verify imported accounts."""
    db = get_session_factory()
    try:
        for account_id in account_ids:
            account = db.get(ForumAccount, account_id)
            if not account:
                continue

            try:
                scraper = ForumScraper(account.platform, db)
                if scraper.test_account(account):
                    account.status = "active"
                    account.last_health_check_at = datetime.utcnow()
                else:
                    account.status = "expired"
            except Exception as e:
                logger.warning("Account %s verification failed: %s", account.username, e)
                account.status = "expired"

            db.commit()
    finally:
        db.close()
