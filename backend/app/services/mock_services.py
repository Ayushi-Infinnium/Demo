"""
Mock AI Services for testing without ML dependencies
Generates realistic synthetic detections for demo/testing purposes
"""
import random
from typing import Dict, List

class MockWhisperService:
    """Mock Whisper that returns synthetic transcription segments"""

    def transcribe_audio(self, file_path: str) -> Dict:
        """Return mock transcription with segments"""
        mock_transcripts = [
            [
                {"text": "I hate all those people", "start": 0.5, "end": 2.3},
                {"text": "they should go back where they came from", "start": 2.5, "end": 5.2},
                {"text": "I will hurt anyone who disagrees", "start": 5.5, "end": 8.1},
            ],
            [
                {"text": "This is normal conversation", "start": 0.5, "end": 2.0},
                {"text": "talking about weather today", "start": 2.5, "end": 4.0},
                {"text": "everything seems fine", "start": 4.5, "end": 6.0},
            ],
        ]
        return {"segments": random.choice(mock_transcripts)}

class MockYOLOService:
    """Mock YOLO that detects violence/weapons in frames"""

    def detect_violence_frames(self, file_path: str, sample_rate: int = 30) -> List[Dict]:
        """Return mock violence detections"""
        detections = []
        # Always return detections for testing (remove randomness)
        num_detections = random.randint(2, 4)
        for _ in range(num_detections):
            detections.append({
                "timestamp": round(random.uniform(1, 10), 2),
                "confidence": round(random.uniform(0.7, 0.95), 2),
                "frame_num": random.randint(30, 300),
                "severity": random.choice(["medium", "high"]),
            })
        return detections

class MockNudeNetService:
    """Mock NudeNet that detects nudity/explicit content in frames"""

    def detect_nudity_frames(self, file_path: str, sample_rate: int = 30) -> List[Dict]:
        """Return mock nudity detections (30% of videos have nudity)"""
        detections = []
        if random.random() < 0.3:  # 30% of videos have nudity
            num_detections = random.randint(1, 2)
            for _ in range(num_detections):
                detections.append({
                    "timestamp": round(random.uniform(2, 10), 2),
                    "confidence": round(random.uniform(0.65, 0.98), 2),
                    "frame_num": random.randint(60, 300),
                    "severity": "high",
                })
        return detections

class MockSpeechAnalyzer:
    """Mock Speech Analyzer using keyword patterns"""

    def analyze_segment(self, text: str, timestamp_start: float, timestamp_end: float, thresholds: Dict) -> List[Dict]:
        """Analyze segment and return detections"""
        detections = []
        text_lower = text.lower()

        # Simple keyword matching
        if any(word in text_lower for word in ["hate", "kill", "stupid", "fool"]):
            confidence = round(random.uniform(0.65, 0.95), 2)
            if confidence >= thresholds.get("threshold_hate_speech", 0.7):
                detections.append({
                    "category": "hate_speech",
                    "confidence": confidence,
                    "severity": "high" if confidence > 0.85 else "medium",
                    "timestamp_start": timestamp_start,
                    "timestamp_end": timestamp_end,
                    "transcript_snippet": text[:100],
                })

        if any(word in text_lower for word in ["will hurt", "gonna kill", "watch out", "will hit"]):
            confidence = round(random.uniform(0.65, 0.95), 2)
            if confidence >= thresholds.get("threshold_threat", 0.7):
                detections.append({
                    "category": "threat",
                    "confidence": confidence,
                    "severity": "high" if confidence > 0.85 else "medium",
                    "timestamp_start": timestamp_start,
                    "timestamp_end": timestamp_end,
                    "transcript_snippet": text[:100],
                })

        return detections
