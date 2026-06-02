"""
Speech Analyzer - NLP-based hate speech and threat detection
Phase 3 implementation - Keyword-based approach (can be enhanced with ML models)
"""
from typing import List, Dict, Optional
import re

class SpeechAnalyzer:
    def __init__(self):
        # Keyword patterns for detection (expandable)
        self.hate_speech_keywords = [
            r'\b(hate|kill|attack)\s+(them|those|people)\b',
            r'\b(stupid|idiot|fool)\s+(people|folks|person)\b',
            r'\b(go\s+back|get\s+out)\b',
        ]

        self.threat_keywords = [
            r'\b(will\s+)?kill\s+(you|me|us|them)\b',
            r'\b(gonna|going\s+to)\s+(hurt|harm|kill)\b',
            r'\b(watch\s+out|be\s+careful)\b',
            r'\bi\s+(will|gonna)\s+(hit|punch|shoot)\b',
        ]

        self.profanity_keywords = [
            r'\b(damn|hell|crap)\b',
            r'\b[a-z]*ass[a-z]*\b',
        ]

    def analyze_hate_speech(self, text: str, threshold: float = 0.7) -> Optional[Dict]:
        """
        Analyze text for hate speech using keyword matching
        Returns: {"confidence": 0.85, "category": "hate_speech", ...} or None
        """
        if not text or len(text.strip()) < 3:
            return None

        text_lower = text.lower()
        matches = 0

        for pattern in self.hate_speech_keywords:
            if re.search(pattern, text_lower, re.IGNORECASE):
                matches += 1

        # Calculate confidence based on matches (simple heuristic)
        confidence = min(0.95, 0.5 + (matches * 0.25))

        if confidence >= threshold:
            return {
                "confidence": confidence,
                "category": "hate_speech",
                "severity": "high" if confidence > 0.85 else "medium"
            }

        return None

    def analyze_threats(self, text: str, threshold: float = 0.7) -> Optional[Dict]:
        """
        Analyze text for threatening language
        Returns: {"confidence": 0.80, "category": "threat", ...} or None
        """
        if not text or len(text.strip()) < 3:
            return None

        text_lower = text.lower()
        matches = 0

        for pattern in self.threat_keywords:
            if re.search(pattern, text_lower, re.IGNORECASE):
                matches += 1

        confidence = min(0.95, 0.6 + (matches * 0.2))

        if confidence >= threshold:
            return {
                "confidence": confidence,
                "category": "threat",
                "severity": "high" if confidence > 0.85 else "medium"
            }

        return None

    def analyze_segment(self, text: str, timestamp_start: float, timestamp_end: float, thresholds: Dict) -> List[Dict]:
        """Analyze a single audio segment for harmful content"""
        detections = []

        # Check for hate speech
        hate_result = self.analyze_hate_speech(text, thresholds.get("threshold_hate_speech", 0.7))
        if hate_result:
            detections.append({
                "category": "hate_speech",
                "confidence": hate_result["confidence"],
                "severity": hate_result["severity"],
                "timestamp_start": timestamp_start,
                "timestamp_end": timestamp_end,
                "transcript_snippet": text
            })

        # Check for threats
        threat_result = self.analyze_threats(text, thresholds.get("threshold_threat", 0.7))
        if threat_result:
            detections.append({
                "category": "threat",
                "confidence": threat_result["confidence"],
                "severity": threat_result["severity"],
                "timestamp_start": timestamp_start,
                "timestamp_end": timestamp_end,
                "transcript_snippet": text
            })

        return detections
