"""SQLAlchemy models used by the unified scan API."""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class RefreshJob(Base):
    """Tracks scan/scrape job runs."""

    __tablename__ = "refresh_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_type = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    processed_items = Column(Integer, default=0)
    total_items = Column(Integer, nullable=True)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)


class ForumAccount(Base):
    """Forum accounts used for scraping."""

    __tablename__ = "forum_accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String, nullable=False)
    username = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")


class Image(Base):
    """Scraped image records."""

    __tablename__ = "images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(String, nullable=False)
    source = Column(String, nullable=True)
    creator = Column(String, nullable=True)
