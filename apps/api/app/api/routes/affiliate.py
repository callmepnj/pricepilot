from fastapi import APIRouter, Header, HTTPException

from app.schemas.search import AffiliateLinkRequest, OutboundClickRequest
from app.services.affiliate.link_service import affiliate_link_service
from app.services.data_store import store

router = APIRouter()


@router.post("/affiliate/generate-link")
async def generate_affiliate_link(payload: AffiliateLinkRequest) -> dict:
    try:
        result = affiliate_link_service.generate_link(
            marketplace=payload.marketplace,
            original_url=payload.original_url,
            product_id=payload.product_id,
            offer_id=payload.offer_id,
            source_page=payload.source_page,
            user_id=payload.user_id,
            campaign_id=payload.campaign_id,
        )
        return result.model_dump()
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/outbound-click")
async def outbound_click(
    payload: OutboundClickRequest,
    x_forwarded_for: str | None = Header(default=None),
    user_agent: str | None = Header(default=None),
) -> dict:
    click = store.record_outbound_click(payload.model_dump(), x_forwarded_for, user_agent)
    return click.model_dump()
