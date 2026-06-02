from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from uuid import UUID

from app.database import get_db, Job, Detection
from app.models.schemas import JobResponse, JobListResponse
from app.services.audio_utils import get_waveform_data

router = APIRouter()

@router.get("/jobs", response_model=List[JobListResponse])
async def list_jobs(db: Session = Depends(get_db)):
    """List all jobs with detection counts"""
    jobs = db.query(Job).all()
    result = []

    for job in jobs:
        detection_counts = db.query(Detection.category, func.count(Detection.id)).filter(
            Detection.job_id == job.id
        ).group_by(Detection.category).all()

        counts = {
            "hate_speech": 0,
            "nudity": 0,
            "violence": 0,
            "threat": 0
        }

        for category, count in detection_counts:
            counts[category] = count

        result.append(JobListResponse(
            id=job.id,
            filename=job.filename,
            file_type=job.file_type,
            status=job.status,
            created_at=job.created_at,
            detection_count=sum(counts.values()),
            hate_speech_count=counts["hate_speech"],
            nudity_count=counts["nudity"],
            violence_count=counts["violence"],
            threat_count=counts["threat"]
        ))

    return result

@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: UUID, db: Session = Depends(get_db)):
    """Get job details with all detections"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return JobResponse(
        id=job.id,
        filename=job.filename,
        file_type=job.file_type,
        status=job.status,
        duration_seconds=job.duration_seconds,
        error_message=job.error_message,
        created_at=job.created_at,
        analyzed_at=job.analyzed_at,
        detections=[{
            "id": d.id,
            "job_id": d.job_id,
            "category": d.category,
            "confidence": d.confidence,
            "timestamp_start": d.timestamp_start,
            "timestamp_end": d.timestamp_end,
            "transcript_snippet": d.transcript_snippet,
            "frame_number": d.frame_number,
            "bounding_box": d.bounding_box,
            "severity": d.severity,
            "created_at": d.created_at
        } for d in job.detections]
    )

@router.get("/jobs/{job_id}/waveform")
async def get_waveform(job_id: UUID, db: Session = Depends(get_db)):
    """Get waveform data for visualization"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.file_type != "audio":
        raise HTTPException(status_code=400, detail="Waveform only available for audio files")

    waveform = get_waveform_data(job.file_path)
    return waveform
