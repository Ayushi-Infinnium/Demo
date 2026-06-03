from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime
import subprocess
import os

from app.database import get_db, Job, Detection, Settings

router = APIRouter()

# Lazy load services to avoid import errors
whisper_service = None
speech_analyzer = None
yolo_service = None
nudenet_service = None

def get_services():
    global whisper_service, speech_analyzer, yolo_service, nudenet_service
    if whisper_service is None:
        try:
            from app.services.whisper_service import WhisperService
            from app.services.speech_analyzer import SpeechAnalyzer
            from app.services.yolo_service import YOLOService
            from app.services.nudenet_service import NudeNetService

            whisper_service = WhisperService()
            speech_analyzer = SpeechAnalyzer()
            yolo_service = YOLOService()
            nudenet_service = NudeNetService()
            print("Loaded real AI services")
        except Exception as e:
            print(f"Could not load real AI services: {e}. Using mock services instead.")
            try:
                from app.services.mock_services import MockWhisperService, MockSpeechAnalyzer, MockYOLOService, MockNudeNetService
                whisper_service = MockWhisperService()
                speech_analyzer = MockSpeechAnalyzer()
                yolo_service = MockYOLOService()
                nudenet_service = MockNudeNetService()
                print("Loaded mock AI services for testing")
            except Exception as e2:
                print(f"Error loading mock services: {e2}")
    return whisper_service, speech_analyzer, yolo_service, nudenet_service

@router.post("/analyze/{job_id}")
async def analyze_file(
    job_id: str,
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
    background_tasks.add_task(run_analysis, job_id)

    return {
        "job_id": str(job_id),
        "status": "processing",
        "message": "Analysis started"
    }

def run_analysis(job_id: str):
    """Run AI analysis pipeline in background"""
    from app.database import SessionLocal

    db = SessionLocal()

    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            return

        print(f"Starting analysis for job {job_id}: {job.filename}")

        # Get settings for thresholds
        settings = db.query(Settings).filter(Settings.id == 1).first()
        thresholds = {
            "threshold_hate_speech": settings.threshold_hate_speech if settings else 0.7,
            "threshold_nudity": settings.threshold_nudity if settings else 0.6,
            "threshold_violence": settings.threshold_violence if settings else 0.65,
            "threshold_threat": settings.threshold_threat if settings else 0.7,
        }

        # Audio analysis
        if job.file_type == "audio":
            analyze_audio(job, db, thresholds)

        # Video analysis
        elif job.file_type == "video":
            analyze_video(job, db, thresholds)

        job.status = "completed"
        job.analyzed_at = datetime.utcnow()
        print(f"Analysis completed for job {job_id}")

    except Exception as e:
        job.status = "failed"
        job.error_message = str(e)
        print(f"Analysis error for job {job_id}: {e}")
        import traceback
        traceback.print_exc()

    finally:
        db.commit()
        db.close()

def analyze_audio(job: Job, db: Session, thresholds: dict):
    """Analyze audio file for hate speech and threats"""
    print(f"Analyzing audio: {job.filename}")

    # Load services
    ws, sa, _, _ = get_services()
    if not ws or not sa:
        print("AI services not available")
        return

    # Transcribe audio
    result = ws.transcribe_audio(job.file_path)
    segments = result.get("segments", [])

    print(f"Transcription complete. Found {len(segments)} segments")

    # Analyze each segment
    for segment in segments:
        text = segment.get("text", "").strip()
        if not text or len(text) < 3:
            continue

        timestamp_start = segment.get("start", 0)
        timestamp_end = segment.get("end", 0)

        # Analyze for harmful content
        detections = sa.analyze_segment(text, timestamp_start, timestamp_end, thresholds)

        # Store detections
        for detection in detections:
            db_detection = Detection(
                job_id=job.id,
                category=detection["category"],
                confidence=detection["confidence"],
                severity=detection["severity"],
                timestamp_start=detection["timestamp_start"],
                timestamp_end=detection["timestamp_end"],
                transcript_snippet=detection.get("transcript_snippet", "")
            )
            db.add(db_detection)

    db.commit()
    print(f"Audio analysis complete for {job.filename}")

def analyze_video(job: Job, db: Session, thresholds: dict):
    """Analyze video file for audio content, nudity, and violence"""
    print(f"Analyzing video: {job.filename}")

    # Load services
    ws, sa, ys, ns = get_services()

    # Extract audio from video
    audio_path = f"/tmp/audio_{job.id}.wav"
    try:
        # Use ffmpeg to extract audio
        cmd = [
            "ffmpeg",
            "-i", job.file_path,
            "-q:a", "9",
            "-n",
            audio_path
        ]
        subprocess.run(cmd, capture_output=True, check=False, timeout=300)

        if os.path.exists(audio_path) and ws and sa:
            # Analyze audio track (same as audio file)
            result = ws.transcribe_audio(audio_path)
            segments = result.get("segments", [])

            for segment in segments:
                text = segment.get("text", "").strip()
                if not text or len(text) < 3:
                    continue

                timestamp_start = segment.get("start", 0)
                timestamp_end = segment.get("end", 0)

                detections = sa.analyze_segment(text, timestamp_start, timestamp_end, thresholds)

                for detection in detections:
                    db_detection = Detection(
                        job_id=job.id,
                        category=detection["category"],
                        confidence=detection["confidence"],
                        severity=detection["severity"],
                        timestamp_start=detection["timestamp_start"],
                        timestamp_end=detection["timestamp_end"],
                        transcript_snippet=detection.get("transcript_snippet", "")
                    )
                    db.add(db_detection)

            # Clean up temp audio
            if os.path.exists(audio_path):
                os.remove(audio_path)
    except Exception as e:
        print(f"Error extracting audio from video: {e}")

    # Detect nudity in frames
    if ns:
        print("Detecting nudity in video frames...")
        nudity_detections = ns.detect_nudity_frames(job.file_path, sample_rate=30)
        for detection in nudity_detections:
            db_detection = Detection(
                job_id=job.id,
                category="nudity",
                confidence=detection.get("confidence", 0.5),
                severity=detection.get("severity", "high"),
                timestamp_start=detection.get("timestamp", 0),
                timestamp_end=detection.get("timestamp", 0),
                frame_number=detection.get("frame_num")
            )
            db.add(db_detection)

    # Detect violence/weapons in frames
    if ys:
        print("Detecting violence/weapons in video frames...")
        violence_detections = ys.detect_violence_frames(job.file_path, sample_rate=30)
        for detection in violence_detections:
            if detection.get("confidence", 0) > thresholds.get("threshold_violence", 0.65):
                db_detection = Detection(
                    job_id=job.id,
                    category="violence",
                    confidence=detection.get("confidence", 0.5),
                    severity=detection.get("severity", "medium"),
                    timestamp_start=detection.get("timestamp", 0),
                    timestamp_end=detection.get("timestamp", 0),
                    frame_number=detection.get("frame_num")
                )
                db.add(db_detection)

    db.commit()
    print(f"Video analysis complete for {job.filename}")
