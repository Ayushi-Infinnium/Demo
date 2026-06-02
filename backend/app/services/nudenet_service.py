"""
NudeNet Service - Explicit content detection
Phase 3 implementation
"""
from typing import List, Dict, Optional
import cv2
import numpy as np

class NudeNetService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NudeNetService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        print("Loading NudeNet model...")
        try:
            from nudenet import NudeDetector
            NudeNetService._model = NudeDetector()
            self._initialized = True
            print("NudeNet model loaded successfully")
        except ImportError:
            print("NudeNet not installed. Install with: pip install nudenet")
            self._initialized = False
        except Exception as e:
            print(f"Error loading NudeNet model: {e}")
            self._initialized = False

    def detect_nudity_frames(self, video_path: str, sample_rate: int = 30) -> List[Dict]:
        """
        Detect nudity/explicit content in video frames
        sample_rate: analyze every Nth frame (30 = ~1fps at 30fps)
        Returns: [{"frame_num": 50, "timestamp": 1.67, "confidence": 0.92, ...}]
        """
        if NudeNetService._model is None:
            return []

        detections = []

        try:
            print(f"Analyzing video for explicit content: {video_path}")
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            frame_num = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_num += 1

                # Skip frames based on sample_rate
                if frame_num % sample_rate != 0:
                    continue

                try:
                    # Save frame temporarily
                    temp_path = f"/tmp/frame_{frame_num}.jpg"
                    cv2.imwrite(temp_path, frame)

                    # Detect nudity
                    result = NudeNetService._model.detect(temp_path)

                    # Check for nudity detection
                    if result and isinstance(result, list):
                        for detection in result:
                            if detection.get("class") == "UNSAFE" or detection.get("class") == "EXPOSED_ANUS" or detection.get("class") == "EXPOSED_ARMPITS" or detection.get("class") == "EXPOSED_BREASTS" or detection.get("class") == "EXPOSED_BUTTOCKS" or detection.get("class") == "EXPOSED_FEMALE_GENITALIA" or detection.get("class") == "EXPOSED_MALE_GENITALIA" or detection.get("class") == "EXPOSED_MALE_GENITALIA_ERECT":
                                timestamp = frame_num / fps
                                confidence = detection.get("confidence", 0.5)

                                if confidence > 0.5:  # Only flag high confidence detections
                                    detections.append({
                                        "frame_num": frame_num,
                                        "timestamp": timestamp,
                                        "confidence": confidence,
                                        "class": detection.get("class", "UNSAFE"),
                                        "severity": "high"
                                    })
                                    break  # Only flag once per frame
                except Exception as e:
                    print(f"Error analyzing frame {frame_num}: {e}")

            cap.release()
            print(f"Video analysis complete. Found {len(detections)} explicit content frames")

        except Exception as e:
            print(f"Error detecting nudity in video: {e}")

        return detections

    def analyze_frame(self, frame_path: str) -> Optional[Dict]:
        """Analyze a single frame for nudity"""
        if NudeNetService._model is None:
            return None

        try:
            result = NudeNetService._model.detect(frame_path)

            if result and isinstance(result, list) and len(result) > 0:
                detection = result[0]
                if detection.get("confidence", 0) > 0.5:
                    return {
                        "unsafe": detection.get("class") in [
                            "EXPOSED_ANUS", "EXPOSED_ARMPITS", "EXPOSED_BREASTS",
                            "EXPOSED_BUTTOCKS", "EXPOSED_FEMALE_GENITALIA",
                            "EXPOSED_MALE_GENITALIA", "EXPOSED_MALE_GENITALIA_ERECT"
                        ],
                        "confidence": detection.get("confidence", 0),
                        "class": detection.get("class", "SAFE")
                    }

        except Exception as e:
            print(f"Error analyzing frame: {e}")

        return None
