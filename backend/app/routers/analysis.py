from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.database import get_db, Job

router = APIRouter()

@router.post("/analyze/{job_id}")
async def analyze_file(
    job_id: UUID,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Trigger analysis for a job (manual trigger)"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.status != "pending":
        raise HTTPException(status_code=400, detail=f"Job status is {job.status}, cannot analyze")

    # Update status to processing
    job.status = "processing"
    db.commit()

    # Add analysis task to background
    background_tasks.add_task(run_analysis, job_id, db)

    return {
        "job_id": str(job_id),
        "status": "processing",
        "message": "Analysis started"
    }

async def run_analysis(job_id: UUID, db: Session):
    """Run AI analysis pipeline in background"""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            return

        # TODO: Implement actual analysis
        # - Load Whisper model
        # - Transcribe audio
        # - Analyze for hate speech and threats
        # - For video: extract audio and frames
        # - Run NudeNet and YOLOv8 on frames
        # - Store detections

        job.status = "completed"
        job.analyzed_at = datetime.utcnow()

    except Exception as e:
        job.status = "failed"
        job.error_message = str(e)
        print(f"Analysis error for job {job_id}: {e}")

    finally:
        db.commit()
