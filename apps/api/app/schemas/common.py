from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


ConnectorMode = Literal[
    "mock",
    "no_affiliate",
    "amazon_associates",
    "earnkaro_manual",
    "affiliate_only",
    "affiliate_api",
    "official_api",
    "partner_feed",
    "merchant_upload",
    "manual_csv",
    "licensed_provider",
    "disabled",
]

BotType = Literal["deterministic", "ai_assisted", "full_ai"]


class DealBreakdown(BaseModel):
    deal_score: float
    label: str
    explanation: str
    price_score: float
    rating_score: float
    review_confidence: float
    delivery_score: float
    seller_score: float
    return_policy_score: float
    warranty_score: float
    price_history_score: float


class PricePoint(BaseModel):
    captured_at: datetime
    price: float
    mrp: float


class MarketplaceOffer(BaseModel):
    id: str
    product_id: str
    marketplace: str
    marketplace_product_id: str
    title_on_marketplace: str
    product_url: str
    affiliate_url: str | None = None
    price: float
    mrp: float
    discount_amount: float
    discount_percentage: float
    rating: float
    review_count: int
    seller_name: str
    seller_rating: float
    seller_trust_score: float
    availability: str
    stock_status: str
    delivery_time: str
    delivery_fee: float
    return_policy: str
    warranty: str
    pincode: str | None = None
    currency: str = "INR"
    last_checked_at: datetime
    badges: list[str] = Field(default_factory=list)
    deal: DealBreakdown | None = None
    data_source: ConnectorMode = "mock"
    last_updated_label: str = "Updated recently"
    is_demo_data: bool = True
    sponsored: bool = False
    price_verified: bool = False
    rating_verified: bool = False
    stock_verified: bool = False
    price_label: str = "Demo price"
    rating_label: str = "Demo rating"
    source_label: str = "Mock/demo data"
    verification_source: str = "mock"


class ReviewInsights(BaseModel):
    summary: str
    pros: list[str]
    cons: list[str]
    trust_signal: str


class ProductSummary(BaseModel):
    id: str
    canonical_title: str
    brand: str
    model: str
    category: str
    subcategory: str
    description: str
    image_url: str
    gallery_images: list[str]
    color: str | None = None
    size: str | None = None
    quantity: str | None = None
    unit: str | None = None
    specifications: dict[str, Any]
    tags: list[str]
    best_offer: MarketplaceOffer
    offers: list[MarketplaceOffer]
    price_history: list[PricePoint]
    review_insights: ReviewInsights
    similar_product_ids: list[str] = Field(default_factory=list)
    alternative_product_ids: list[str] = Field(default_factory=list)
    ai_summary: str
    disclosures: list[str] = Field(default_factory=list)
    similarity_score: float = 0.0
    accuracy_score: float = 0.0
    confidence: float = 0.0
    match_label: str = "Unvalidated"
    rejection_reason: str | None = None
    ranking_reason: str | None = None
    image_verified: bool = False
    image_source: str = "placeholder"
    price_source: str = "mock"


class AgentStep(BaseModel):
    id: str
    trace_id: str
    agent_name: str
    step_name: str
    input_json: dict[str, Any]
    output_json: dict[str, Any]
    decision_json: dict[str, Any]
    confidence: float
    status: str
    error_message: str | None = None
    latency_ms: int
    created_at: datetime


class ConnectorCall(BaseModel):
    id: str
    trace_id: str
    connector_name: str
    request_json: dict[str, Any]
    response_summary_json: dict[str, Any]
    status_code: int
    error_message: str | None = None
    latency_ms: int
    created_at: datetime


class BotRun(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    id: str
    trace_id: str
    bot_name: str
    bot_type: BotType
    step_name: str
    input_json: dict[str, Any]
    output_json: dict[str, Any]
    decision_json: dict[str, Any]
    confidence: float
    status: str
    error_message: str | None = None
    latency_ms: int
    model_used: str | None = None
    tokens_used: int | None = None
    cost_estimate: float | None = None
    created_at: datetime


class AgentTrace(BaseModel):
    id: str
    user_id: str | None = None
    session_id: str | None = None
    query: str
    query_type: str
    image_url: str | None = None
    pincode: str | None = None
    status: str
    final_result_count: int
    started_at: datetime
    completed_at: datetime | None = None
    total_latency_ms: int
    error_message: str | None = None
    steps: list[AgentStep] = Field(default_factory=list)
    connector_calls: list[ConnectorCall] = Field(default_factory=list)
    bot_runs: list[BotRun] = Field(default_factory=list)


class SavedProductItem(BaseModel):
    id: str
    user_id: str | None = None
    product_id: str
    created_at: str


class AffiliateLinkResult(BaseModel):
    original_url: str
    affiliate_url: str
    tracking_id: str | None = None
    marketplace: str
    mode: ConnectorMode
    generated_at: str
    warning: str | None = None


class BuyLinkResolution(BaseModel):
    success: bool
    clicked_url: str
    original_url: str
    affiliate_url: str | None = None
    affiliate_network: str | None = None
    marketplace: str
    mode: str
    reason: str
    warning: str | None = None


class AffiliateLinkRecord(BaseModel):
    id: str
    marketplace: str
    original_url: str
    affiliate_network: str
    affiliate_url: str | None = None
    affiliate_tag: str | None = None
    product_title: str | None = None
    product_id: str | None = None
    candidate_id: str | None = None
    status: str
    notes: str | None = None
    created_at: str
    updated_at: str


class OutboundClick(BaseModel):
    id: str
    trace_id: str | None = None
    user_id: str | None = None
    session_id: str | None = None
    product_id: str
    offer_id: str | None = None
    candidate_id: str | None = None
    marketplace: str
    original_url: str
    affiliate_url: str | None = None
    clicked_url: str
    affiliate_network: str | None = None
    tracking_id: str | None = None
    campaign_id: str | None = None
    source_page: str
    clicked_at: str
    user_agent_hash: str
    referrer: str | None = None
    ip_hash: str
    conversion_status: str


class BotConfig(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    id: str
    name: str
    bot_type: BotType
    marketplace: str | None = None
    enabled: bool
    model_name: str | None = None
    max_tokens: int | None = None
    timeout_ms: int
    retry_count: int
    fallback_strategy: str
    avg_latency_ms: int
    success_rate: float
    error_rate: float
    llm_token_usage: int
    estimated_cost: float
    last_run: str | None = None
    fallback_count: int


class AffiliateProgram(BaseModel):
    id: str
    program_name: str
    marketplace: str
    website_url: str
    application_status: str
    application_date: str | None = None
    approval_date: str | None = None
    rejection_reason: str | None = None
    affiliate_id: str | None = None
    affiliate_tag: str | None = None
    api_key_env_name: str | None = None
    api_token_env_name: str | None = None
    commission_type: str | None = None
    payout_method: str | None = None
    minimum_payout: str | None = None
    payment_cycle: str | None = None
    notes: str | None = None
    integration_mode: ConnectorMode
    is_active: bool
    created_at: str
    updated_at: str


class AffiliateChecklistItem(BaseModel):
    id: str
    item_name: str
    category: str
    status: str
    notes: str | None = None
    required_for: str
    created_at: str
    updated_at: str


class CompliancePage(BaseModel):
    id: str
    page_slug: str
    title: str
    status: str
    last_reviewed_at: str
    content_version: str
    content: str


class ContactMessage(BaseModel):
    id: str
    name: str
    email: str
    subject: str
    message: str
    category: str
    status: str
    created_at: str


class ApiMessage(BaseModel):
    status: str
    message: str
