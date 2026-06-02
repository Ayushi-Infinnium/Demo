from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db, Settings
from app.models.schemas import SettingsResponse, SettingsUpdate

router = APIRouter()

@router.get("/settings", response_model=SettingsResponse)
async def get_settings(db: Session = Depends(get_db)):
    """Get current settings"""
    settings = db.query(Settings).filter(Settings.id == 1).first()

    if not settings:
        # Create default settings if not exist
        settings = Settings(id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return SettingsResponse(
        id=settings.id,
        language=settings.language,
        threshold_hate_speech=settings.threshold_hate_speech,
        threshold_nudity=settings.threshold_nudity,
        threshold_violence=settings.threshold_violence,
        threshold_threat=settings.threshold_threat,
        updated_at=settings.updated_at
    )

@router.put("/settings", response_model=SettingsResponse)
async def update_settings(
    settings_update: SettingsUpdate,
    db: Session = Depends(get_db)
):
    """Update settings"""
    settings = db.query(Settings).filter(Settings.id == 1).first()

    if not settings:
        settings = Settings(id=1)
        db.add(settings)

    # Update only provided fields
    if settings_update.language is not None:
        settings.language = settings_update.language

    if settings_update.threshold_hate_speech is not None:
        if not (0 <= settings_update.threshold_hate_speech <= 1):
            raise HTTPException(status_code=400, detail="Threshold must be between 0 and 1")
        settings.threshold_hate_speech = settings_update.threshold_hate_speech

    if settings_update.threshold_nudity is not None:
        if not (0 <= settings_update.threshold_nudity <= 1):
            raise HTTPException(status_code=400, detail="Threshold must be between 0 and 1")
        settings.threshold_nudity = settings_update.threshold_nudity

    if settings_update.threshold_violence is not None:
        if not (0 <= settings_update.threshold_violence <= 1):
            raise HTTPException(status_code=400, detail="Threshold must be between 0 and 1")
        settings.threshold_violence = settings_update.threshold_violence

    if settings_update.threshold_threat is not None:
        if not (0 <= settings_update.threshold_threat <= 1):
            raise HTTPException(status_code=400, detail="Threshold must be between 0 and 1")
        settings.threshold_threat = settings_update.threshold_threat

    settings.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(settings)

    return SettingsResponse(
        id=settings.id,
        language=settings.language,
        threshold_hate_speech=settings.threshold_hate_speech,
        threshold_nudity=settings.threshold_nudity,
        threshold_violence=settings.threshold_violence,
        threshold_threat=settings.threshold_threat,
        updated_at=settings.updated_at
    )
