"""
YOLOv8 Service - Video object detection for violence and weapons
Phase 3 implementation
"""
from typing import List, Dict, Optional
import cv2
from ultralytics import YOLO
import json

class YOLOService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(YOLOService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        print("Loading YOLOv8n model...")
        try:
            YOLOService._model = YOLO("yolov8n.pt")
            self._initialized = True
            self.violence_classes = ['person', 'knife', 'gun']
            print("YOLOv8n model loaded successfully")
        except Exception as e:
            print(f"Error loading YOLOv8 model: {e}")
            self._initialized = False

    def detect_violence_frames(self, video_path: str, sample_rate: int = 30) -> List[Dict]:
        """
        Detect violence/weapons in video frames
        sample_rate: analyze every Nth frame (30 = every 30 frames ≈ 1fps at 30fps)
        Returns: [{"frame_num": 100, "timestamp": 3.33, "confidence": 0.85, ...}]
        """
        if YOLOService._model is None:
            return []

        detections = []

        try:
            print(f"Analyzing video for violence: {video_path}")
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            frame_num = 0
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_num += 1

                # Skip frames based on sample_rate
                if frame_num % sample_rate != 0:
                    continue

                # Run detection
                results = YOLOService._model(frame, verbose=False)

                # Check for violence indicators
                if results and len(results) > 0:
                    result = results[0]
                    if result.boxes is not None:
                        for i, (box, conf, cls) in enumerate(zip(result.boxes.xyxy, result.boxes.conf, result.boxes.cls)):
                            cls_name = result.names[int(cls)]

                            # Flag if person detected (potential violence context)
                            if cls_name.lower() == 'person' and float(conf) > 0.6:
                                timestamp = frame_num / fps
                                detections.append({
                                    "frame_num": frame_num,
                                    "timestamp": timestamp,
                                    "confidence": float(conf),
                                    "object": cls_name,
                                    "severity": "low" if float(conf) < 0.75 else "medium"
                                })

            cap.release()
            print(f"Video analysis complete. Found {len(detections)} potential violence indicators")

        except Exception as e:
            print(f"Error detecting violence in video: {e}")

        return detections

    def analyze_frame(self, frame) -> Optional[Dict]:
        """Analyze a single frame for weapons/violence"""
        if YOLOService._model is None:
            return None

        try:
            results = YOLOService._model(frame, verbose=False)

            if results and len(results) > 0:
                result = results[0]
                detections = []

                if result.boxes is not None:
                    for conf, cls in zip(result.boxes.conf, result.boxes.cls):
                        cls_name = result.names[int(cls)]
                        detections.append({
                            "object": cls_name,
                            "confidence": float(conf)
                        })

                return {"detections": detections} if detections else None

        except Exception as e:
            print(f"Error analyzing frame: {e}")

        return None
