import librosa
from typing import Optional
import subprocess
import json

def get_audio_duration(file_path: str) -> Optional[float]:
    """Get audio duration in seconds"""
    try:
        y, sr = librosa.load(file_path, sr=None)
        duration = librosa.get_duration(y=y, sr=sr)
        return float(duration)
    except Exception as e:
        print(f"Error getting audio duration: {e}")
        return None


def get_video_duration(file_path: str) -> Optional[float]:
    """Get video duration in seconds using ffprobe"""
    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1:noprint_wrappers=1",
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return float(result.stdout.strip())
    except Exception as e:
        print(f"Error getting video duration with ffprobe: {e}")

    # Fallback: return None if ffprobe not available
    return None


def get_waveform_data(file_path: str, num_points: int = 1000) -> dict:
    """Extract waveform amplitude data for visualization"""
    try:
        y, sr = librosa.load(file_path, sr=None, mono=True)

        # Downsample to num_points
        step = len(y) // num_points
        if step > 0:
            waveform = y[::step][:num_points]
        else:
            waveform = y

        # Normalize to -1 to 1
        if len(waveform) > 0:
            max_val = max(abs(waveform.min()), abs(waveform.max()))
            if max_val > 0:
                waveform = waveform / max_val

        return {
            "data": waveform.tolist(),
            "sample_rate": sr
        }
    except Exception as e:
        print(f"Error extracting waveform: {e}")
        return {"data": [], "sample_rate": 0}