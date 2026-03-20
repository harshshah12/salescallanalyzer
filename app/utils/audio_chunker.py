import os
from pydub import AudioSegment
from app.config import settings


def chunk_audio(file_path: str) -> list[str]:
    """Split audio into chunks of WHISPER_CHUNK_DURATION_MINUTES minutes."""
    chunk_ms = settings.whisper_chunk_duration_minutes * 60 * 1000
    audio = AudioSegment.from_file(file_path)

    if len(audio) <= chunk_ms:
        return [file_path]

    chunks = []
    base = os.path.splitext(file_path)[0]
    for i, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk = audio[start: start + chunk_ms]
        chunk_path = f"{base}_chunk{i}.mp3"
        chunk.export(chunk_path, format="mp3")
        chunks.append(chunk_path)

    return chunks


def cleanup_chunks(chunks: list[str], original: str):
    """Remove temporary chunk files (keep original)."""
    for path in chunks:
        if path != original and os.path.exists(path):
            os.remove(path)
