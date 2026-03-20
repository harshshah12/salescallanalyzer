from fastapi import APIRouter, HTTPException
from app.services import calls as call_service

router = APIRouter(prefix="/api/calls", tags=["calls"])


@router.get("")
async def list_calls(skip: int = 0, limit: int = 20):
    calls = await call_service.list_calls(skip=skip, limit=limit)
    return [
        {
            "id": str(c.id),
            "status": c.status,
            "agent_name": c.metadata.agent_name,
            "customer_name": c.metadata.customer_name,
            "duration_seconds": c.metadata.duration_seconds,
            "file_name": c.metadata.file_name,
            "created_at": c.created_at,
            "sentiment": c.analysis.sentiment if c.analysis else None,
            "overall_score": c.analysis.overall_score if c.analysis else None,
        }
        for c in calls
    ]


@router.get("/{call_id}/status")
async def get_call_status(call_id: str):
    call = await call_service.get_call(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return {
        "id": str(call.id),
        "status": call.status,
        "agent_name": call.metadata.agent_name,
        "customer_name": call.metadata.customer_name,
        "duration_seconds": call.metadata.duration_seconds,
        "file_name": call.metadata.file_name,
        "created_at": call.created_at,
        "sentiment": call.analysis.sentiment if call.analysis else None,
        "overall_score": call.analysis.overall_score if call.analysis else None,
    }


@router.get("/{call_id}")
async def get_call(call_id: str):
    call = await call_service.get_call(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return call


@router.delete("/{call_id}")
async def delete_call(call_id: str):
    deleted = await call_service.delete_call(call_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Call not found")
    return {"message": "Call deleted"}
