import os
import shutil
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db, Job, Settings
from app.models.schemas import UploadResponse
from app.services.audio_utils import get_audio_duration, get_video_duration

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")

@router.post("/upload", response_model=List[UploadResponse])
async def upload_files(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload single or multiple audio/video files"""
    responses = []
    errors = []

    for file in files:
        try:
            # Validate file type
            allowed_extensions = {"mp3", "wav", "m4a", "flac", "mp4", "avi", "mov", "mkv"}
            file_ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""

            if not file_ext or file_ext not in allowed_extensions:
                errors.append(f"{file.filename}: Invalid file type")
                continue

            # Determine if audio or video
            audio_exts = {"mp3", "wav", "m4a", "flac"}
            file_type = "audio" if file_ext in audio_exts else "video"

            # Create unique filename to avoid conflicts
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(file.filename)
            unique_filename = f"{name}_{timestamp}{ext}"
            file_path = os.path.join(UPLOAD_DIR, unique_filename)

            os.makedirs(UPLOAD_DIR, exist_ok=True)

            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Get duration
            duration = None
            try:
                if file_type == "audio":
                    duration = get_audio_duration(file_path)
                else:
                    duration = get_video_duration(file_path)
            except Exception as e:
                print(f"Warning: Could not get duration for {file.filename}: {e}")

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

        except Exception as e:
            errors.append(f"{file.filename}: {str(e)}")
            print(f"Error uploading {file.filename}: {e}")

    if not responses:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to upload files: {'; '.join(errors)}"
        )

    return responses