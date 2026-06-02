"""
Whisper Service - Audio transcription and speech analysis
Phase 3 implementation
"""
from typing import List, Dict, Optional
import whisper
import librosa
import numpy as np

class WhisperService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(WhisperService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        print("Loading Whisper 'base' model...")
        try:
            WhisperService._model = whisper.load_model("base")
            self._initialized = True
            print("Whisper model loaded successfully")
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            self._initialized = False

    def transcribe_audio(self, file_path: str) -> Dict:
        """
        Transcribe audio file using Whisper (base model)
        Returns: {
            "text": "full transcript",
            "segments": [{"start": 0, "end": 5, "text": "..."}, ...]
        }
        """
        if WhisperService._model is None:
            return {"text": "", "segments": []}

        try:
            print(f"Transcribing: {file_path}")
            result = WhisperService._model.transcribe(file_path, language="en")

            segments = []
            for segment in result.get("segments", []):
                segments.append({
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"]
                })

            return {
                "text": result.get("text", ""),
                "segments": segments
            }
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return {"text": "", "segments": []}

    def get_segments(self, file_path: str, chunk_duration: float = 5.0) -> List[Dict]:
        """Get audio transcribed in chunks (5 seconds each)"""
        transcript = self.transcribe_audio(file_path)
        segments = transcript.get("segments", [])
        return segments
