import os
import aiofiles
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from app.config import settings
from app.services import calls as call_service
from app.services.audio import validate_audio_file, get_audio_duration, convert_to_mp3
from app.services.transcription import transcribe_audio
from app.services.analysis import analyze_transcript, extract_names
from app.models.call import CallStatus

router = APIRouter(prefix="/api", tags=["upload"])


async def process_call(call_id: str, file_path: str):
    """Background task: transcribe + analyze a call."""
    from app.services.calls import get_call, update_status, save_transcript, save_analysis
    call = await get_call(call_id)
    if not call:
        return

    try:
        # Transcribe
        await update_status(call, CallStatus.transcribing)
        mp3_path = convert_to_mp3(file_path)
        duration = get_audio_duration(mp3_path)
        transcript = await transcribe_audio(mp3_path)
        call = await save_transcript(call, transcript, duration)

        # Analyze
        await update_status(call, CallStatus.analyzing)
        analysis = await analyze_transcript(transcript.full_text)
        names = await extract_names(transcript.full_text)
        call = await get_call(call_id)
        call.metadata.agent_name = names["agent_name"]
        call.metadata.customer_name = names["customer_name"]
        await save_analysis(call, analysis)

    except Exception as e:
        call = await get_call(call_id)
        if call:
            call.status = CallStatus.failed
            await call.save()
        raise e


@router.post("/upload")
async def upload_call(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    content = await file.read()
    valid, error = validate_audio_file(file.filename, len(content))
    if not valid:
        raise HTTPException(status_code=400, detail=error)

    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, file.filename)

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    call = await call_service.create_call(
        agent_name="",
        customer_name="",
        file_name=file.filename,
        file_size=len(content),
    )

    background_tasks.add_task(process_call, str(call.id), file_path)

    return {"call_id": str(call.id), "status": call.status, "message": "Processing started"}
