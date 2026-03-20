import os
from openai import AsyncOpenAI
from app.config import settings
from app.models.call import Transcript, TranscriptSegment
from app.utils.audio_chunker import chunk_audio, cleanup_chunks


async def transcribe_audio(file_path: str) -> Transcript:
    """Transcribe audio file using Whisper, chunking if needed."""
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    chunks = chunk_audio(file_path)
    all_segments: list[TranscriptSegment] = []
    full_texts: list[str] = []
    time_offset = 0.0

    try:
        for chunk_path in chunks:
            with open(chunk_path, "rb") as f:
                response = await client.audio.transcriptions.create(
                    model=settings.openai_whisper_model,
                    file=f,
                    response_format="verbose_json",
                    timestamp_granularities=["segment"],
                )

            for seg in (response.segments or []):
                # Handle both object and dict responses from openai SDK versions
                if isinstance(seg, dict):
                    start = seg.get("start", 0.0)
                    end = seg.get("end", 0.0)
                    text = seg.get("text", "").strip()
                else:
                    start = seg.start
                    end = seg.end
                    text = seg.text.strip()

                all_segments.append(TranscriptSegment(
                    speaker="unknown",
                    start_time=start + time_offset,
                    end_time=end + time_offset,
                    text=text,
                ))

            full_texts.append(response.text)

            # Estimate offset from last segment end time
            if response.segments:
                last = response.segments[-1]
                time_offset += last.get("end", 0.0) if isinstance(last, dict) else last.end

    finally:
        cleanup_chunks(chunks, file_path)

    full_text = " ".join(full_texts)
    agent_pct, customer_pct = _estimate_talk_time(all_segments)

    return Transcript(
        full_text=full_text,
        segments=all_segments,
        agent_talk_time_pct=agent_pct,
        customer_talk_time_pct=customer_pct,
    )


def _estimate_talk_time(segments: list[TranscriptSegment]) -> tuple[float, float]:
    """Simple 50/50 split since speaker diarization isn't available via Whisper alone."""
    # Without diarization, we alternate agent/customer by segment index as a heuristic
    agent_time = 0.0
    customer_time = 0.0
    for i, seg in enumerate(segments):
        duration = seg.end_time - seg.start_time
        if i % 2 == 0:
            seg.speaker = "agent"
            agent_time += duration
        else:
            seg.speaker = "customer"
            customer_time += duration

    total = agent_time + customer_time
    if total == 0:
        return 50.0, 50.0
    return round(agent_time / total * 100, 1), round(customer_time / total * 100, 1)
