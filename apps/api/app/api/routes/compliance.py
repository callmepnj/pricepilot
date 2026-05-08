from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import require_admin
from app.schemas.search import CompliancePagePatchRequest, ContactRequest
from app.services.data_store import store

router = APIRouter()


@router.get("/compliance/pages")
async def list_compliance_pages() -> dict:
    return {"pages": [page.model_dump() for page in store.list_compliance_pages()]}


@router.get("/compliance/pages/{slug}")
async def get_compliance_page(slug: str) -> dict:
    page = store.get_compliance_page(slug)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return page.model_dump()


@router.patch("/admin/compliance/pages/{slug}")
async def update_compliance_page(slug: str, payload: CompliancePagePatchRequest, _: dict = Depends(require_admin)) -> dict:
    page = store.get_compliance_page(slug)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return store.update_compliance_page(slug, payload.model_dump(exclude_none=True)).model_dump()


@router.post("/contact")
async def create_contact_message(payload: ContactRequest) -> dict:
    return store.add_contact_message(payload.model_dump())
