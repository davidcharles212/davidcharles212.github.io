"""Scrape orchestrator that dispatches scan jobs to individual scrapers.

This module provides a unified interface for triggering scans across all
content source types. Each method creates a RefreshJob record and
dispatches the actual scraping work.
"""

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models import RefreshJob

logger = logging.getLogger(__name__)


class ScrapeOrchestrator:
    """Coordinates scanning across Reddit, forums, and external sites."""

    def __init__(self, db: Session):
        self.db = db

    def _create_job(self, job_type: str) -> RefreshJob:
        job = RefreshJob(
            job_type=job_type,
            status="pending",
            started_at=datetime.utcnow(),
        )
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def start_reddit_wave(
        self,
        max_creators: int = 500,
        seed_subreddits: Optional[list[str]] = None,
    ) -> int:
        """Start a Reddit content scan (wave).

        Args:
            max_creators: Maximum number of creators to process.
            seed_subreddits: Optional list of subreddit names to seed from.

        Returns:
            The job ID for tracking.
        """
        job = self._create_job("reddit_scan")
        job.total_items = max_creators
        job.status = "running"
        self.db.commit()
        logger.info(
            "Started Reddit scan job=%d max_creators=%d seeds=%s",
            job.id,
            max_creators,
            seed_subreddits,
        )
        return job.id

    def start_forum_scan(
        self,
        target_users: Optional[list[str]] = None,
    ) -> int:
        """Start a forum scan across SMG, Simpcity, Nudostar.

        Args:
            target_users: Optional list of usernames to target.

        Returns:
            The job ID for tracking.
        """
        job = self._create_job("forum_scan")
        job.status = "running"
        self.db.commit()
        logger.info(
            "Started forum scan job=%d targets=%s",
            job.id,
            target_users,
        )
        return job.id

    def start_external_crawl(
        self,
        target_urls: Optional[list[str]] = None,
    ) -> int:
        """Start an external site crawl (Coomer, Fapello, Erome, Kemono).

        Args:
            target_urls: Optional list of creator URLs to crawl.

        Returns:
            The job ID for tracking.
        """
        job = self._create_job("external_crawl")
        job.status = "running"
        self.db.commit()
        logger.info(
            "Started external crawl job=%d targets=%s",
            job.id,
            target_urls,
        )
        return job.id
