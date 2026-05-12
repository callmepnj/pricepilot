from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import get_settings
from app.schemas.search import ImageSearchResponse, SearchRequest
from app.services.agent_state.recorder import recorder
from app.services.agents.image_search_agent import image_search_agent
from app.services.data_store import DISCLOSURES, store
from app.services.search_engine import search_engine

router = APIRouter()
settings = get_settings()


@router.post("/image-search", response_model=ImageSearchResponse)
async def image_search(
    image: UploadFile = File(...),
    pincode: str | None = Form(default=None),
    category: str | None = Form(default=None),
) -> ImageSearchResponse:
    if image.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(status_code=400, detail="Unsupported image type")
    payload = await image.read()
    if not payload:
        raise HTTPException(status_code=400, detail="Image file is empty")
    size_mb = len(payload) / (1024 * 1024)
    if size_mb > settings.max_image_size_mb:
        raise HTTPException(status_code=400, detail="Image exceeds size limit")

    trace = store.create_trace(query=image.filename or "uploaded-image", query_type="image", pincode=pincode, image_url=image.filename)
    inference = image_search_agent.infer(image.filename or "uploaded-image")
    recorder.record_step(
        trace.id,
        "ImageSearchAgent",
        "infer_from_upload",
        {"filename": image.filename, "size_mb": round(size_mb, 2), "category": category},
        {
            "detected_category": inference["detected_category"],
            "detected_brand": inference["detected_brand"],
            "detected_text": inference["detected_text"],
        },
        {"confidence": inference["confidence"]},
        confidence=inference["confidence"],
    )
    search_response = await search_engine.search_with_existing_trace(
        SearchRequest(
            query=f"{inference['detected_brand'] or ''} {inference['detected_category']}".strip(),
            pincode=pincode,
            category=category or inference["detected_category"],
        ),
        trace.id,
    )
    return ImageSearchResponse(
        detected_category=inference["detected_category"],
        detected_brand=inference["detected_brand"],
        detected_text=inference["detected_text"],
        similar_products=inference["similar_products"],
        marketplace_results=search_response.products,
        confidence=inference["confidence"],
        agent_trace_id=trace.id,
        disclosures=DISCLOSURES,
    )
