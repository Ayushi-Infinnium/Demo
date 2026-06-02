from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import UUID

# Job Schemas
class JobCreate(BaseModel):
    filename: str
    file_type: str  # 'audio' or 'video'
    file_path: str


class DetectionResponse(BaseModel):
    id: int
    job_id: UUID
    category: str
    confidence: float
    timestamp_start: float
    timestamp_end: float
    transcript_snippet: Optional[str] = None
    frame_number: Optional[int] = None
    bounding_box: Optional[str] = None
    severity: str
    created_at: datetime

    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: UUID
    filename: str
    file_type: str
    status: str
    duration_seconds: Optional[float] = None
    error_message: Optional[str] = None
    created_at: datetime
    analyzed_at: Optional[datetime] = None
    detections: List[DetectionResponse] = []

    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    id: UUID
    filename: str
    file_type: str
    status: str
    created_at: datetime
    detection_count: int = 0
    hate_speech_count: int = 0
    nudity_count: int = 0
    violence_count: int = 0
    threat_count: int = 0

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    job_id: UUID
    filename: str
    status: str
    created_at: datetime


class WaveformData(BaseModel):
    data: List[float]
    sample_rate: int


class SettingsResponse(BaseModel):
    id: int
    language: str
    threshold_hate_speech: float
    threshold_nudity: float
    threshold_violence: float
    threshold_threat: float
    updated_at: datetime

    class Config:
        from_attributes = True


class SettingsUpdate(BaseModel):
    language: Optional[str] = None
    threshold_hate_speech: Optional[float] = None
    threshold_nudity: Optional[float] = None
    threshold_violence: Optional[float] = None
    threshold_threat: Optional[float] = None


class InsightsResponse(BaseModel):
    total_files: int
    total_detections: int
    detections_by_category: dict
    most_common_category: Optional[str] = None
    detections_by_severity: dict
    avg_confidence: float