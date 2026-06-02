from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from uuid import UUID
import io
import csv
from datetime import datetime

from app.database import get_db, Job, Detection

router = APIRouter()

@router.get("/export/csv/{job_id}")
async def export_csv(job_id: UUID, db: Session = Depends(get_db)):
    """Export detections as CSV"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    detections = db.query(Detection).filter(Detection.job_id == job_id).all()

    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Timestamp Start", "Timestamp End", "Category", "Confidence",
        "Severity", "Transcript", "Frame Number", "Bounding Box"
    ])

    for detection in detections:
        writer.writerow([
            detection.timestamp_start,
            detection.timestamp_end,
            detection.category,
            f"{detection.confidence:.2f}",
            detection.severity,
            detection.transcript_snippet or "",
            detection.frame_number or "",
            detection.bounding_box or ""
        ])

    output.seek(0)
    filename = f"report_{job.filename}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/export/pdf/{job_id}")
async def export_pdf(job_id: UUID, db: Session = Depends(get_db)):
    """Export detections as PDF report"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # TODO: Implement PDF generation with ReportLab
    # - Include file metadata
    # - List all detections with timestamps
    # - Include charts/graphs
    # - Add summary statistics

    return {
        "status": "pending",
        "message": "PDF generation not yet implemented"
    }
