import os
import librosa
from pydub import AudioSegment
from app.config import settings


def get_audio_duration(file_path: str) -> float:
    """Return duration in seconds using librosa."""
    try:
        duration = librosa.get_duration(path=file_path)
        return duration
    except Exception:
        # Fallback to pydub
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0


def convert_to_mp3(file_path: str) -> str:
    """Convert audio to mp3 if not already. Returns path to mp3 file.
    WAV files are accepted by Whisper directly, so skip conversion for them."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext in (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"):
        return file_path  # Whisper accepts these natively
    mp3_path = os.path.splitext(file_path)[0] + ".mp3"
    audio = AudioSegment.from_file(file_path)
    audio.export(mp3_path, format="mp3")
    return mp3_path


def validate_audio_file(filename: str, size_bytes: int) -> tuple[bool, str]:
    """Validate file format and size."""
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext not in settings.allowed_formats_list:
        return False, f"Format '{ext}' not allowed. Allowed: {settings.allowed_audio_formats}"
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        return False, f"File too large. Max size: {settings.max_upload_size_mb}MB"
    return True, ""
