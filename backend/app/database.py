import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text, Identity
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import uuid

DATABASE_URL = os.getenv("DATABASE_URL", "mssql+pyodbc:///?odbc_connect=Driver={ODBC Driver 17 for SQL Server};Server=localhost;Database=ClarityGuardDB;Trusted_Connection=yes;")

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Job(Base):
    __tablename__ = "jobs"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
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

    id = Column(Integer, Identity(start=1, increment=1), primary_key=True)
    job_id = Column(UNIQUEIDENTIFIER, ForeignKey("jobs.id"), nullable=False)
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