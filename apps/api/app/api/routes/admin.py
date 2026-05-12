from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse

from app.core.auth import require_admin
from app.schemas.search import AffiliateLinkTestRequest, AffiliateLinkUpsertRequest, BotPatchRequest, IntegrationModePatchRequest
from app.services.affiliate.link_service import buy_link_resolver
from app.services.data_store import store

router = APIRouter()


@router.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(_: dict = Depends(require_admin)) -> str:
    """Serve the admin dashboard HTML with embedded data"""
    overview_data = {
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
        "recent_traces": [trace.model_dump() for trace in store.list_traces()[:8]],
    }
    
    connectors_html = "".join([
        f"""
        <div class="connector-card">
            <div class="connector-name">{c['marketplace'].upper()}</div>
            <div class="connector-info">
                <span class="badge badge-mode">{c['mode']}</span>
                <span class="badge badge-freshness">{c['freshness']}</span>
            </div>
            <div class="connector-latency">{c['avg_latency_ms']} ms</div>
        </div>
        """
        for c in overview_data.get("connectors", [])
    ])
    
    traces_html = "".join([
        f"""
        <div class="trace-card">
            <div class="trace-query">{t['query']}</div>
            <div class="trace-meta">
                <span>{t['final_result_count']} results</span>
                <span>{t['total_latency_ms']} ms</span>
            </div>
        </div>
        """
        for t in overview_data.get("recent_traces", [])
    ])
    
    totals_html = "".join([
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{key.replace('_', ' ').title()}</div>
        </div>
        """
        for key, value in overview_data["totals"].items()
    ])

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>DealLens Admin Dashboard</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
                color: #e2e8f0;
                min-height: 100vh;
                padding: 40px 20px;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
            }}
            
            .header {{
                margin-bottom: 40px;
            }}
            
            .header h1 {{
                font-size: 2.5rem;
                font-weight: 700;
                margin-bottom: 8px;
                background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }}
            
            .header p {{
                color: #94a3b8;
                font-size: 1rem;
            }}
            
            .refresh-info {{
                margin-top: 12px;
                color: #64748b;
                font-size: 0.875rem;
            }}
            
            .metrics {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 16px;
                margin-bottom: 40px;
            }}
            
            .metric-card {{
                background: rgba(30, 41, 59, 0.8);
                border: 1px solid rgba(148, 163, 184, 0.2);
                border-radius: 12px;
                padding: 24px;
                backdrop-filter: blur(10px);
                transition: all 0.3s ease;
            }}
            
            .metric-card:hover {{
                border-color: rgba(96, 165, 250, 0.4);
                background: rgba(30, 41, 59, 1);
                transform: translateY(-2px);
            }}
            
            .metric-value {{
                font-size: 2rem;
                font-weight: 700;
                color: #60a5fa;
                margin-bottom: 8px;
            }}
            
            .metric-label {{
                font-size: 0.875rem;
                color: #94a3b8;
            }}
            
            .section {{
                margin-bottom: 40px;
            }}
            
            .section-title {{
                font-size: 1.5rem;
                font-weight: 600;
                margin-bottom: 20px;
                color: #f1f5f9;
            }}
            
            .grid-2 {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                gap: 24px;
            }}
            
            .card {{
                background: rgba(30, 41, 59, 0.8);
                border: 1px solid rgba(148, 163, 184, 0.2);
                border-radius: 12px;
                padding: 24px;
                backdrop-filter: blur(10px);
            }}
            
            .connector-card {{
                background: rgba(51, 65, 85, 0.5);
                border: 1px solid rgba(148, 163, 184, 0.1);
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 12px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                transition: all 0.2s ease;
            }}
            
            .connector-card:hover {{
                background: rgba(51, 65, 85, 0.8);
                border-color: rgba(96, 165, 250, 0.3);
            }}
            
            .connector-name {{
                font-weight: 600;
                color: #f1f5f9;
                min-width: 100px;
            }}
            
            .connector-info {{
                display: flex;
                gap: 8px;
            }}
            
            .connector-latency {{
                color: #94a3b8;
                font-size: 0.875rem;
                min-width: 80px;
                text-align: right;
            }}
            
            .badge {{
                display: inline-block;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 500;
            }}
            
            .badge-mode {{
                background: rgba(59, 130, 246, 0.2);
                color: #60a5fa;
                border: 1px solid rgba(59, 130, 246, 0.3);
            }}
            
            .badge-freshness {{
                background: rgba(34, 197, 94, 0.2);
                color: #22c55e;
                border: 1px solid rgba(34, 197, 94, 0.3);
            }}
            
            .trace-card {{
                background: rgba(51, 65, 85, 0.5);
                border: 1px solid rgba(148, 163, 184, 0.1);
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 12px;
                transition: all 0.2s ease;
            }}
            
            .trace-card:hover {{
                background: rgba(51, 65, 85, 0.8);
                border-color: rgba(96, 165, 250, 0.3);
            }}
            
            .trace-query {{
                font-weight: 500;
                color: #f1f5f9;
                margin-bottom: 8px;
                word-break: break-word;
            }}
            
            .trace-meta {{
                display: flex;
                gap: 16px;
                font-size: 0.875rem;
                color: #94a3b8;
            }}
            
            .empty-state {{
                text-align: center;
                padding: 40px 20px;
                color: #64748b;
            }}
            
            .footer {{
                margin-top: 60px;
                padding-top: 20px;
                border-top: 1px solid rgba(148, 163, 184, 0.1);
                text-align: center;
                color: #64748b;
                font-size: 0.875rem;
            }}
            
            @media (max-width: 768px) {{
                .header h1 {{
                    font-size: 1.875rem;
                }}
                
                .metrics {{
                    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                    gap: 12px;
                }}
                
                .metric-card {{
                    padding: 16px;
                }}
                
                .metric-value {{
                    font-size: 1.5rem;
                }}
                
                .grid-2 {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Admin Dashboard</h1>
                <p>DealLens AI System Overview</p>
                <div class="refresh-info">Live metrics • Auto-refreshes every 30 seconds</div>
            </div>
            
            <div class="section">
                <div class="section-title">Key Metrics</div>
                <div class="metrics">
                    {totals_html}
                </div>
            </div>
            
            <div class="section">
                <div class="grid-2">
                    <div class="card">
                        <div class="section-title">Connector Health</div>
                        {connectors_html if connectors_html else '<div class="empty-state">No connectors available</div>'}
                    </div>
                    
                    <div class="card">
                        <div class="section-title">Recent Traces</div>
                        {traces_html if traces_html else '<div class="empty-state">No recent traces</div>'}
                    </div>
                </div>
            </div>
            
            <div class="footer">
                <p>DealLens AI © 2026 • Status: Operational</p>
            </div>
        </div>
        
        <script>
            async function refreshDashboard() {{
                try {{
                    location.reload();
                }} catch (e) {{
                    console.error('Dashboard refresh failed:', e);
                }}
            }}
            
            // Auto-refresh every 30 seconds
            setInterval(refreshDashboard, 30000);
        </script>
    </body>
    </html>
    """
    return html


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


@router.get("/admin/search-quality")
async def search_quality(_: dict = Depends(require_admin)) -> dict:
    summary = store.search_quality_summary()
    summary["source_distribution"] = dict(summary["source_distribution"])
    return summary


@router.get("/admin/affiliate-links")
async def affiliate_links(_: dict = Depends(require_admin)) -> dict:
    return {"links": [link.model_dump() for link in store.list_affiliate_links()]}


@router.post("/admin/affiliate-links")
async def create_affiliate_link(payload: AffiliateLinkUpsertRequest, _: dict = Depends(require_admin)) -> dict:
    return store.create_affiliate_link(payload.model_dump()).model_dump()


@router.patch("/admin/affiliate-links/{link_id}")
async def update_affiliate_link(link_id: str, payload: dict, _: dict = Depends(require_admin)) -> dict:
    try:
        return store.update_affiliate_link(link_id, payload).model_dump()
    except StopIteration as error:
        raise HTTPException(status_code=404, detail="Affiliate link not found") from error


@router.delete("/admin/affiliate-links/{link_id}")
async def delete_affiliate_link(link_id: str, _: dict = Depends(require_admin)) -> dict:
    try:
        return store.delete_affiliate_link(link_id).model_dump()
    except StopIteration as error:
        raise HTTPException(status_code=404, detail="Affiliate link not found") from error


@router.post("/admin/affiliate-links/test")
async def test_affiliate_link(payload: AffiliateLinkTestRequest, _: dict = Depends(require_admin)) -> dict:
    try:
        result = buy_link_resolver.resolve(
            trace_id=None,
            product_id="admin-test",
            candidate_id="admin-test",
            marketplace=payload.marketplace,
            original_url=payload.original_url,
            source_page="admin_affiliate_links",
        )
        return {
            "success": result.success,
            "resolved_url": result.clicked_url,
            "affiliate_network": result.affiliate_network,
            "mode": result.mode,
            "warning": result.warning,
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/admin/integration-modes")
async def integration_modes(_: dict = Depends(require_admin)) -> list[dict]:
    return list(store.connector_configs.values())


@router.patch("/admin/integration-modes/{marketplace}")
async def update_integration_mode(marketplace: str, payload: IntegrationModePatchRequest, _: dict = Depends(require_admin)) -> dict:
    if marketplace not in store.connector_configs:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    return store.update_integration_mode(marketplace, payload.model_dump()).copy()
