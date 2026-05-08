from fastapi import APIRouter, HTTPException

from app.services.data_store import store

router = APIRouter()


@router.get("/agent-state/{trace_id}")
async def get_agent_state(trace_id: str) -> dict:
    trace = store.get_trace(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.model_dump()
