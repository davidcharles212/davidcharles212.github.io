"""Unified scan trigger API.

Provides a single set of endpoints to trigger content scanning across
all source types: Reddit, forums (SMG, Simpcity, Nudostar), and
external sites (Coomer, Fapello, Erome, Kemono).

Existing /api/scraping/start-wave and /api/discovery/* endpoints remain
unchanged for backwards compatibility.
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/scan", tags=["scan"])


class ScanRequest(BaseModel):
    source: str = "all"  # all | reddit | forums | external
    targets: list[str] = []
    max_items: int = 500


@router.post("/start")
def start_unified_scan(
    req: ScanRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Start a content scan across one or more source types.

    Args:
        req.source: Which sources to scan (all, reddit, forums, external)
        req.targets: Optional seed targets (subreddits for reddit,
                     usernames for forums, URLs for external)
        req.max_items: Maximum items to fetch per source
    """
    from app.services.scrape_orchestrator import ScrapeOrchestrator

    orchestrator = ScrapeOrchestrator(db)

    if req.source == "all":
        job_ids = []
        job_ids.append(orchestrator.start_reddit_wave(max_creators=req.max_items))
        job_ids.append(orchestrator.start_forum_scan())
        job_ids.append(orchestrator.start_external_crawl())
        return {
            "status": "started",
            "job_ids": job_ids,
            "sources": ["reddit", "forums", "external"],
        }

    elif req.source == "reddit":
        job_id = orchestrator.start_reddit_wave(
            max_creators=req.max_items,
            seed_subreddits=req.targets if req.targets else None,
        )
        return {"status": "started", "job_id": job_id, "source": "reddit"}

    elif req.source == "forums":
        # Check for active forum accounts before starting
        from app.models import ForumAccount

        active_count = (
            db.query(ForumAccount)
            .filter(ForumAccount.status == "active")
            .count()
        )
        if active_count == 0:
            raise HTTPException(
                400,
                "No active forum accounts. Import accounts first.",
            )
        job_id = orchestrator.start_forum_scan(
            target_users=req.targets if req.targets else None,
        )
        return {"status": "started", "job_id": job_id, "source": "forums"}

    elif req.source == "external":
        job_id = orchestrator.start_external_crawl(
            target_urls=req.targets if req.targets else None,
        )
        return {"status": "started", "job_id": job_id, "source": "external"}

    else:
        raise HTTPException(400, f"Unknown source: {req.source}")


@router.get("/status")
def get_scan_status(db: Session = Depends(get_db)):
    """Get status of all running and recent scans."""
    from app.models import RefreshJob

    cutoff = datetime.utcnow() - timedelta(hours=24)
    jobs = (
        db.query(RefreshJob)
        .filter(RefreshJob.started_at > cutoff)
        .order_by(RefreshJob.started_at.desc())
        .limit(20)
        .all()
    )

    running = []
    recent = []
    for j in jobs:
        entry = {
            "id": j.id,
            "job_type": j.job_type,
            "status": j.status,
            "processed_items": j.processed_items,
            "total_items": j.total_items,
            "started_at": j.started_at.isoformat() if j.started_at else None,
        }
        if j.status in ("pending", "running"):
            running.append(entry)
        else:
            recent.append(entry)

    return {"running": running, "recent": recent}


@router.get("/sources")
def get_source_health(db: Session = Depends(get_db)):
    """Get health/availability of each source type."""
    from app.models import ForumAccount

    forum_accounts = (
        db.query(
            ForumAccount.platform,
            func.count(ForumAccount.id).label("total"),
            func.sum(
                case((ForumAccount.status == "active", 1), else_=0)
            ).label("active"),
        )
        .group_by(ForumAccount.platform)
        .all()
    )

    forums_health = {}
    for row in forum_accounts:
        forums_health[row.platform] = {
            "total": row.total,
            "active": row.active,
        }

    return {
        "reddit": {"status": "available", "note": "No auth required"},
        "forums": forums_health,
        "external": {
            "status": "available",
            "note": "Coomer, Fapello, Erome, Kemono",
        },
    }
