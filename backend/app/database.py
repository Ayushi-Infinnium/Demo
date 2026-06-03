import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import uuid

# Use SQLite for development, SQL Server for production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./clarity_guard.db")

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Job(Base):
    __tablename__ = "jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String(255), nullable=False)
    file_type = Column(String(10), nullable=False)  # 'audio' or 'video'
    file_path = Column(String(500), nullable=False)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    duration_seconds = Column(Float)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    analyzed_at = Column(DateTime)

    detections = relationship("Detection", back_populates="job", cascade="all, delete-orphan")


class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(36), ForeignKey("jobs.id"), nullable=False)
    category = Column(String(50), nullable=False)  # hate_speech, nudity, violence, threat
    confidence = Column(Float, nullable=False)
    timestamp_start = Column(Float, nullable=False)
    timestamp_end = Column(Float, nullable=False)
    transcript_snippet = Column(Text)
    frame_number = Column(Integer)
    bounding_box = Column(Text)  # JSON string
    severity = Column(String(10), nullable=False)  # low, medium, high
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("Job", back_populates="detections")


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, default=1)
    language = Column(String(10), default="en")
    threshold_hate_speech = Column(Float, default=0.7)
    threshold_nudity = Column(Float, default=0.6)
    threshold_violence = Column(Float, default=0.65)
    threshold_threat = Column(Float, default=0.7)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables"""
    Base.metadata.create_all(bind=engine)