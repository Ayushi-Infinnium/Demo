from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db, Job, Detection
from app.models.schemas import InsightsResponse

router = APIRouter()

@router.get("/insights", response_model=InsightsResponse)
async def get_insights(db: Session = Depends(get_db)):
    """Get aggregated insights and statistics"""
    total_files = db.query(func.count(Job.id)).scalar() or 0

    total_detections = db.query(func.count(Detection.id)).scalar() or 0

    detections_by_category = db.query(
        Detection.category,
        func.count(Detection.id)
    ).group_by(Detection.category).all()

    category_dict = {
        "hate_speech": 0,
        "nudity": 0,
        "violence": 0,
        "threat": 0
    }

    for category, count in detections_by_category:
        category_dict[category] = count

    most_common_category = None
    if detections_by_category:
        most_common = max(detections_by_category, key=lambda x: x[1])
        most_common_category = most_common[0]

    detections_by_severity = db.query(
        Detection.severity,
        func.count(Detection.id)
    ).group_by(Detection.severity).all()

    severity_dict = {
        "low": 0,
        "medium": 0,
        "high": 0
    }

    for severity, count in detections_by_severity:
        severity_dict[severity] = count

    avg_confidence_result = db.query(func.avg(Detection.confidence)).scalar()
    avg_confidence = float(avg_confidence_result) if avg_confidence_result else 0.0

    return InsightsResponse(
        total_files=total_files,
        total_detections=total_detections,
        detections_by_category=category_dict,
        most_common_category=most_common_category,
        detections_by_severity=severity_dict,
        avg_confidence=avg_confidence
    )
