from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import require_admin
from app.schemas.search import BotPatchRequest, IntegrationModePatchRequest
from app.services.data_store import store

router = APIRouter()


@router.get("/admin/connectors")
async def connectors(_: dict = Depends(require_admin)) -> list[dict]:
    return store.connector_health()


@router.get("/admin/agent-runs")
async def agent_runs(_: dict = Depends(require_admin)) -> dict:
    return {"traces": [trace.model_dump() for trace in store.list_traces()]}


@router.get("/admin/bots")
async def bots(_: dict = Depends(require_admin)) -> dict:
    return {"bots": [bot.model_dump() for bot in store.list_bots()]}


@router.patch("/admin/bots/{bot_name}")
async def update_bot(bot_name: str, payload: BotPatchRequest, _: dict = Depends(require_admin)) -> dict:
    if bot_name not in store.ai_bots:
        raise HTTPException(status_code=404, detail="Bot not found")
    return store.update_bot(bot_name, payload.model_dump(exclude_none=True)).model_dump()


@router.get("/admin/bot-runs")
async def bot_runs(_: dict = Depends(require_admin)) -> dict:
    return {
        "traces": [trace.model_dump() for trace in store.list_traces()],
        "bot_runs": [run.model_dump() for run in store.list_bot_runs()],
    }


@router.get("/admin/bot-runs/{trace_id}")
async def bot_runs_for_trace(trace_id: str, _: dict = Depends(require_admin)) -> dict:
    trace = store.get_trace(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.model_dump()


@router.post("/admin/sync/{marketplace}")
async def sync_marketplace(marketplace: str, _: dict = Depends(require_admin)) -> dict:
    return {"marketplace": marketplace, "status": "queued", "mode": store.connector_configs.get(marketplace, {}).get("mode", "mock")}


@router.get("/admin/overview")
async def overview(_: dict = Depends(require_admin)) -> dict:
    return {
        "totals": {
            "searches": len(store.search_history),
            "products": len(store.catalog),
            "offers": sum(len(product.offers) for product in store.catalog.values()),
            "users": 1,
            "alerts": len(store.alerts),
            "saved_products": len(store.saved_products),
            "outbound_clicks": len(store.outbound_clicks),
            "active_connectors": len(store.connector_health()),
            "failed_connector_calls": len([run for run in store.bot_runs if run.status == "error"]),
            "average_search_latency_ms": round(
                sum(trace.total_latency_ms for trace in store.list_traces()) / max(len(store.list_traces()), 1), 2
            ),
        },
        "connectors": store.connector_health(),
        "most_searched": store.most_searched(),
        "biggest_price_drops": store.biggest_price_drops(),
        "recent_traces": [trace.model_dump() for trace in store.list_traces()[:8]],
    }


@router.get("/admin/affiliate-readiness")
async def affiliate_readiness(_: dict = Depends(require_admin)) -> dict:
    return {
        "checklist": [item.model_dump() for item in store.affiliate_checklist],
        "programs": [program.model_dump() for program in store.affiliate_programs],
    }


@router.patch("/admin/affiliate-readiness/{checklist_id}")
async def update_affiliate_readiness(checklist_id: str, payload: dict, _: dict = Depends(require_admin)) -> dict:
    return store.update_checklist_item(checklist_id, payload.get("status", "pending"), payload.get("notes")).model_dump()


@router.get("/admin/affiliate-programs")
async def affiliate_programs(_: dict = Depends(require_admin)) -> list[dict]:
    return [program.model_dump() for program in store.affiliate_programs]


@router.get("/admin/outbound-clicks")
async def outbound_clicks(_: dict = Depends(require_admin)) -> dict:
    return {"clicks": [click.model_dump() for click in store.outbound_clicks]}


@router.get("/admin/integration-modes")
async def integration_modes(_: dict = Depends(require_admin)) -> list[dict]:
    return list(store.connector_configs.values())


@router.patch("/admin/integration-modes/{marketplace}")
async def update_integration_mode(marketplace: str, payload: IntegrationModePatchRequest, _: dict = Depends(require_admin)) -> dict:
    if marketplace not in store.connector_configs:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    return store.update_integration_mode(marketplace, payload.model_dump()).copy()
