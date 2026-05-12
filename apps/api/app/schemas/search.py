from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import (
    AffiliateChecklistItem,
    AffiliateLinkRecord,
    AffiliateLinkResult,
    AffiliateProgram,
    AgentTrace,
    BotConfig,
    BotRun,
    CompliancePage,
    OutboundClick,
    ProductSummary,
    SavedProductItem,
    BuyLinkResolution,
)


class SearchFilters(BaseModel):
    marketplaces: list[str] = Field(default_factory=list)
    brands: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    price_min: float | None = None
    price_max: float | None = None
    rating_min: float | None = None
    delivery_speed: str | None = None
    availability: str | None = None
    discount_min: float | None = None
    return_policy: str | None = None


class SearchRequest(BaseModel):
    query: str
    pincode: str | None = None
    category: str | None = None
    filters: SearchFilters = Field(default_factory=SearchFilters)
    sort: str = "best_deal"
    user_id: str | None = None


class QueryIntent(BaseModel):
    intent: str
    product_name: str | None = None
    category: str | None = None
    subcategory: str | None = None
    brand: str | None = None
    model: str | None = None
    color: str | None = None
    size: str | None = None
    quantity: str | None = None
    gender: str | None = None
    use_case: str | None = None
    budget_min: float | None = None
    budget_max: float | None = None
    urgency: str | None = None
    location_required: bool = False
    marketplace_preference: list[str] = Field(default_factory=list)
    raw_query: str
    storage: str | None = None
    sort: str | None = None


class SearchRecommendation(BaseModel):
    highlights: list[dict[str, str]] = Field(default_factory=list)
    reasoning: str


class SearchResponse(BaseModel):
    query_id: str
    normalized_query: QueryIntent
    products: list[ProductSummary]
    facets: dict[str, list[str]]
    agent_trace_id: str
    partial_failures: list[str] = Field(default_factory=list)
    recommendation: SearchRecommendation | None = None
    disclosures: list[str] = Field(default_factory=list)


class ImageSearchResponse(BaseModel):
    detected_category: str
    detected_brand: str | None = None
    detected_text: str | None = None
    similar_products: list[ProductSummary]
    marketplace_results: list[ProductSummary]
    confidence: float
    agent_trace_id: str
    disclosures: list[str] = Field(default_factory=list)


class CompareRequest(BaseModel):
    product_ids: list[str]


class CompareResponse(BaseModel):
    products: list[ProductSummary]


class AlertCreateRequest(BaseModel):
    product_id: str
    target_price: float
    email: str | None = None
    phone: str | None = None
    notification_type: str = "email"
    user_id: str | None = None


class SavedCreateRequest(BaseModel):
    product_id: str
    user_id: str | None = None


class AuthLoginRequest(BaseModel):
    email: str
    password: str


class BotPatchRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    enabled: bool | None = None
    timeout_ms: int | None = None
    retry_count: int | None = None
    fallback_strategy: str | None = None
    model_name: str | None = None
    max_tokens: int | None = None


class IntegrationModePatchRequest(BaseModel):
    mode: str
    enabled: bool = True


class CompliancePagePatchRequest(BaseModel):
    status: str | None = None
    content: str | None = None
    content_version: str | None = None


class ContactRequest(BaseModel):
    name: str
    email: str
    subject: str
    message: str
    category: str = "general"

    @field_validator("name", "subject", "message", "email")
    @classmethod
    def non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned


class AffiliateLinkRequest(BaseModel):
    marketplace: str
    original_url: str
    product_id: str
    offer_id: str
    user_id: str | None = None
    campaign_id: str | None = None
    source_page: str


class AffiliateResolveRequest(BaseModel):
    trace_id: str | None = None
    product_id: str
    candidate_id: str
    marketplace: str
    original_url: str
    source_page: str


class AffiliateLinkUpsertRequest(BaseModel):
    marketplace: str
    original_url: str
    affiliate_network: str
    affiliate_url: str | None = None
    affiliate_tag: str | None = None
    product_title: str | None = None
    product_id: str | None = None
    candidate_id: str | None = None
    status: str = "active"
    notes: str | None = None


class AffiliateLinkTestRequest(BaseModel):
    marketplace: str
    original_url: str


class OutboundClickRequest(BaseModel):
    trace_id: str | None = None
    product_id: str
    offer_id: str | None = None
    candidate_id: str | None = None
    marketplace: str
    original_url: str
    affiliate_url: str | None = None
    clicked_url: str | None = None
    affiliate_network: str | None = None
    tracking_id: str | None = None
    campaign_id: str | None = None
    source_page: str
    user_id: str | None = None
    session_id: str | None = None
    referrer: str | None = None


class AdminOverview(BaseModel):
    totals: dict[str, Any]
    connectors: list[dict[str, Any]]
    most_searched: list[dict[str, Any]]
    biggest_price_drops: list[dict[str, Any]]
    recent_traces: list[AgentTrace]


class BotDashboardResponse(BaseModel):
    bots: list[BotConfig]


class BotRunsResponse(BaseModel):
    traces: list[AgentTrace]
    bot_runs: list[BotRun]


class AffiliateDashboardResponse(BaseModel):
    checklist: list[AffiliateChecklistItem]
    programs: list[AffiliateProgram]


class CompliancePagesResponse(BaseModel):
    pages: list[CompliancePage]


class OutboundClicksResponse(BaseModel):
    clicks: list[OutboundClick]


class SavedProductsResponse(BaseModel):
    items: list[SavedProductItem]


class AffiliateLinkResponse(AffiliateLinkResult):
    pass


class AffiliateResolveResponse(BuyLinkResolution):
    pass


class AffiliateLinksResponse(BaseModel):
    links: list[AffiliateLinkRecord]
