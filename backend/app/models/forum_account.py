from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.database import Base


class ForumAccount(Base):
    __tablename__ = "forum_accounts"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50), nullable=False, index=True)
    username = Column(String(100), nullable=False)
    password = Column(String(255), default="")
    email = Column(String(255), default="")
    cookies_json = Column(Text, default="{}")
    cookies_expires_at = Column(DateTime, nullable=True)
    status = Column(String(20), default="active", index=True)
    last_health_check_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
