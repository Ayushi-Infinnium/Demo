import os
import shutil
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db, Job, Settings
from app.models.schemas import UploadResponse
from app.services.audio_utils import get_audio_duration

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")

@router.post("/upload", response_model=List[UploadResponse])
async def upload_files(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload single or multiple audio/video files"""
    responses = []

    for file in files:
        # Validate file type
        allowed_extensions = {"mp3", "wav", "m4a", "flac", "mp4", "avi", "mov", "mkv"}
        file_ext = file.filename.split(".")[-1].lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type .{file_ext} not allowed. Allowed: {allowed_extensions}"
            )

        # Determine if audio or video
        audio_exts = {"mp3", "wav", "m4a", "flac"}
        file_type = "audio" if file_ext in audio_exts else "video"

        # Save file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get duration
        duration = get_audio_duration(file_path) if file_type == "audio" else None

        # Create job record
        job = Job(
            filename=file.filename,
            file_type=file_type,
            file_path=file_path,
            status="pending",
            duration_seconds=duration
        )
        db.add(job)
        db.commit()
        db.refresh(job)

        responses.append(UploadResponse(
            job_id=job.id,
            filename=job.filename,
            status=job.status,
            created_at=job.created_at
        ))

    return responses