"""
Database models for the news agent web service.
"""

import json
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), default="")
    is_active = Column(Boolean, default=True)
    language = Column(String(10), default="en")
    category = Column(String(50), default="general")
    source = Column(String(50), default="newsapi")
    delivery_method = Column(String(50), default="email")
    verified = Column(Boolean, default=False)
    unsubscribe_token = Column(String(64), unique=True)
    subscribed_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    delivery_logs = relationship("DeliveryLog", back_populates="subscriber")


class Article(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    source = Column(String(255))
    summary_en = Column(Text)
    content_full = Column(Text)
    url = Column(String(1000), unique=True, index=True)
    url_to_image = Column(String(1000))
    published_at = Column(DateTime)
    category = Column(String(50), default="general")
    provider = Column(String(50), default="newsapi")
    translations = Column(Text)
    processed_at = Column(DateTime, default=datetime.utcnow)

    delivery_logs = relationship("DeliveryLog", back_populates="article")


class DeliveryLog(Base):
    __tablename__ = "delivery_logs"

    id = Column(Integer, primary_key=True, index=True)
    subscriber_id = Column(Integer, ForeignKey("subscribers.id"), nullable=True)
    article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=True)
    delivery_method = Column(String(50), default="email")
    status = Column(String(50), default="sent")
    error_message = Column(Text, nullable=True)
    delivered_at = Column(DateTime, default=datetime.utcnow)

    subscriber = relationship("Subscriber", back_populates="delivery_logs")
    article = relationship("Article", back_populates="delivery_logs")


class ScheduleConfig(Base):
    __tablename__ = "schedule_config"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), unique=True)
    name = Column(String(255))
    enabled = Column(Boolean, default=True)
    cron_expression = Column(String(100), default="0 21 * * *")
    category = Column(String(50), default="general")
    provider = Column(String(50), default="newsapi")
    delivery_method = Column(String(50), default="email")
    query = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
