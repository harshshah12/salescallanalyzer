from beanie import PydanticObjectId
from datetime import datetime
from app.models.call import Call, CallStatus, CallMetadata, Transcript, Analysis


async def create_call(agent_name: str, customer_name: str, file_name: str, file_size: int) -> Call:
    call = Call(
        metadata=CallMetadata(
            agent_name=agent_name,
            customer_name=customer_name,
            file_name=file_name,
            file_size_bytes=file_size,
        )
    )
    await call.insert()
    return call


async def get_call(call_id: str) -> Call | None:
    return await Call.get(PydanticObjectId(call_id))


async def list_calls(skip: int = 0, limit: int = 20) -> list[Call]:
    return await Call.find().skip(skip).limit(limit).sort(-Call.created_at).to_list()


async def delete_call(call_id: str) -> bool:
    call = await get_call(call_id)
    if not call:
        return False
    await call.delete()
    return True


async def update_status(call: Call, status: CallStatus) -> Call:
    call.status = status
    call.updated_at = datetime.utcnow()
    await call.save()
    return call


async def save_transcript(call: Call, transcript: Transcript, duration: float) -> Call:
    call.transcript = transcript
    call.metadata.duration_seconds = duration
    call.updated_at = datetime.utcnow()
    await call.save()
    return call


async def save_analysis(call: Call, analysis: Analysis) -> Call:
    call.analysis = analysis
    call.status = CallStatus.complete
    call.updated_at = datetime.utcnow()
    await call.save()
    return call
