export type ConnectorMode =
  | "mock"
  | "no_affiliate"
  | "amazon_associates"
  | "earnkaro_manual"
  | "affiliate_only"
  | "affiliate_api"
  | "official_api"
  | "partner_feed"
  | "merchant_upload"
  | "manual_csv"
  | "licensed_provider"
  | "disabled";

export type MarketplaceStatus =
  | ConnectorMode
  | "partner_required"
  | "manual_feed_required"
  | "licensed_data_required"
  | "unavailable";

export type BotType = "deterministic" | "ai_assisted" | "full_ai";

export type ProductBadge =
  | "Best Overall Deal"
  | "Lowest Price"
  | "Fastest Delivery"
  | "Trusted Seller"
  | "Best Value"
  | "Highest Rated"
  | "Price Drop";

export type AffiliateChecklistStatus = "not_started" | "pending" | "completed" | "not_applicable";

export type AffiliateApplicationStatus = "not_applied" | "applied" | "approved" | "rejected" | "paused" | "disabled";

export interface DealBreakdown {
  deal_score: number;
  label: ProductBadge;
  explanation: string;
  price_score: number;
  rating_score: number;
  review_confidence: number;
  delivery_score: number;
  seller_score: number;
  return_policy_score: number;
  warranty_score: number;
  price_history_score: number;
}

export type SpecificationValue =
  | string
  | number
  | boolean
  | null
  | SpecificationValue[]
  | { [key: string]: SpecificationValue };

export interface PricePoint {
  captured_at: string;
  price: number;
  mrp: number;
}

export type PriceHistoryPoint = PricePoint;

export interface MarketplaceOffer {
  id: string;
  product_id: string;
  marketplace: string;
  marketplace_product_id: string;
  title_on_marketplace: string;
  product_url: string;
  affiliate_url?: string | null;
  price: number;
  mrp: number;
  discount_amount: number;
  discount_percentage: number;
  rating: number;
  review_count: number;
  seller_name: string;
  seller_rating: number;
  seller_trust_score: number;
  availability: string;
  stock_status: string;
  delivery_time: string;
  delivery_fee: number;
  return_policy: string;
  warranty: string;
  pincode?: string | null;
  currency: string;
  last_checked_at: string;
  badges: ProductBadge[];
  deal: DealBreakdown;
  data_source: ConnectorMode;
  last_updated_label: string;
  is_demo_data: boolean;
  sponsored?: boolean;
  price_verified: boolean;
  rating_verified: boolean;
  stock_verified: boolean;
  price_label: string;
  rating_label: string;
  source_label: string;
  verification_source: string;
}

export interface ReviewInsights {
  summary: string;
  pros: string[];
  cons: string[];
  trust_signal: string;
}

export interface ProductSummary {
  id: string;
  canonical_title: string;
  brand: string;
  model: string;
  category: string;
  subcategory: string;
  description: string;
  image_url: string;
  gallery_images: string[];
  color?: string | null;
  size?: string | null;
  quantity?: string | null;
  unit?: string | null;
  specifications: Record<string, SpecificationValue>;
  tags: string[];
  best_offer: MarketplaceOffer;
  offers: MarketplaceOffer[];
  price_history: PricePoint[];
  review_insights: ReviewInsights;
  similar_product_ids: string[];
  alternative_product_ids: string[];
  ai_summary: string;
  disclosures: string[];
  similarity_score: number;
  accuracy_score: number;
  confidence: number;
  match_label: string;
  rejection_reason?: string | null;
  ranking_reason?: string | null;
  image_verified: boolean;
  image_source: string;
  price_source: string;
}

export interface SearchFilters {
  marketplaces?: string[];
  brands?: string[];
  categories?: string[];
  price_min?: number;
  price_max?: number;
  rating_min?: number;
  delivery_speed?: string;
  availability?: string;
  discount_min?: number;
  return_policy?: string;
}

export interface SearchRequest {
  query: string;
  pincode?: string | null;
  category?: string | null;
  filters?: SearchFilters;
  sort?: string;
  user_id?: string | null;
}

export interface QueryIntent {
  intent: string;
  product_name?: string | null;
  category?: string | null;
  subcategory?: string | null;
  brand?: string | null;
  model?: string | null;
  color?: string | null;
  size?: string | null;
  quantity?: string | null;
  gender?: string | null;
  use_case?: string | null;
  budget_min?: number | null;
  budget_max?: number | null;
  urgency?: string | null;
  location_required: boolean;
  marketplace_preference: string[];
  raw_query: string;
  storage?: string | null;
  sort?: string | null;
}

export interface SearchResponse {
  success?: boolean;
  query?: string | null;
  mode?: string;
  trace_id?: string | null;
  query_id: string;
  normalized_query: QueryIntent;
  products: ProductSummary[];
  results?: SearchResultItem[];
  groups?: ProductGroup[];
  facets: {
    marketplaces: string[];
    brands: string[];
    categories: string[];
  };
  agent_trace_id: string;
  total_results?: number;
  page?: number;
  limit?: number;
  total_pages?: number;
  sort?: string;
  partial_failures: string[];
  recommendation?: {
    reasoning: string;
    highlights: Array<{ product_id: string; reason: string }>;
  };
  disclosures: string[];
  disclaimer?: string;
}

export interface SearchResultItem {
  id: string;
  product_group_id?: string | null;
  title: string;
  cleaned_title: string;
  brand?: string | null;
  model?: string | null;
  category: string;
  marketplace: string;
  original_url: string;
  resolved_buy_url: string;
  affiliate_url?: string | null;
  affiliate_network?: string | null;
  image_url: string;
  image_verified: boolean;
  price?: number | null;
  price_display: string;
  mrp?: number | null;
  discount_percentage?: number | null;
  price_verified: boolean;
  price_source: string;
  price_label: string;
  rating?: number | null;
  rating_verified: boolean;
  review_count?: number | null;
  stock_status: string;
  stock_verified: boolean;
  delivery_time?: string | null;
  delivery_verified: boolean;
  seller_name?: string | null;
  similarity_score: number;
  accuracy_score: number;
  deal_score: number;
  match_label: string;
  data_source: string;
  last_checked_at: string;
  disclaimer: string;
}

export interface ProductGroup {
  group_id: string;
  canonical_title: string;
  brand: string;
  model: string;
  category: string;
  image_url: string;
  best_offer: SearchResultItem;
  lowest_price?: number | null;
  highest_price?: number | null;
  offer_count: number;
  marketplaces: string[];
  offers: SearchResultItem[];
}

export interface CompareResponse {
  products: ProductSummary[];
}

export interface AlertItem {
  id: string;
  user_id?: string | null;
  product_id: string;
  target_price: number;
  email?: string | null;
  phone?: string | null;
  notification_type: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface SavedProductItem {
  id: string;
  user_id?: string | null;
  product_id: string;
  created_at: string;
}

export interface AgentStep {
  id: string;
  trace_id: string;
  agent_name: string;
  step_name: string;
  input_json: Record<string, unknown>;
  output_json: Record<string, unknown>;
  decision_json: Record<string, unknown>;
  confidence: number;
  status: string;
  error_message?: string | null;
  latency_ms: number;
  created_at: string;
}

export interface ConnectorCall {
  id: string;
  trace_id: string;
  connector_name: string;
  request_json: Record<string, unknown>;
  response_summary_json: Record<string, unknown>;
  status_code: number;
  error_message?: string | null;
  latency_ms: number;
  created_at: string;
}

export interface BotRun {
  id: string;
  trace_id: string;
  bot_name: string;
  bot_type: BotType;
  step_name: string;
  input_json: Record<string, unknown>;
  output_json: Record<string, unknown>;
  decision_json: Record<string, unknown>;
  confidence: number;
  status: string;
  error_message?: string | null;
  latency_ms: number;
  model_used?: string | null;
  tokens_used?: number | null;
  cost_estimate?: number | null;
  created_at: string;
}

export interface AgentTrace {
  id: string;
  user_id?: string | null;
  session_id?: string | null;
  query: string;
  query_type: string;
  image_url?: string | null;
  pincode?: string | null;
  status: string;
  final_result_count: number;
  started_at: string;
  completed_at?: string | null;
  total_latency_ms: number;
  error_message?: string | null;
  steps: AgentStep[];
  connector_calls: ConnectorCall[];
  bot_runs: BotRun[];
}

export interface ConnectorHealth {
  marketplace: string;
  status: MarketplaceStatus;
  mode: ConnectorMode;
  supports_pincode: boolean;
  supports_affiliate: boolean;
  rate_limit_per_minute: number;
  avg_latency_ms: number;
  freshness: string;
}

export interface BotConfig {
  id: string;
  name: string;
  bot_type: BotType;
  marketplace?: string | null;
  enabled: boolean;
  model_name?: string | null;
  max_tokens?: number | null;
  timeout_ms: number;
  retry_count: number;
  fallback_strategy: string;
  avg_latency_ms: number;
  success_rate: number;
  error_rate: number;
  llm_token_usage: number;
  estimated_cost: number;
  last_run?: string | null;
  fallback_count: number;
}

export interface AffiliateProgram {
  id: string;
  program_name: string;
  marketplace: string;
  website_url: string;
  application_status: AffiliateApplicationStatus;
  application_date?: string | null;
  approval_date?: string | null;
  rejection_reason?: string | null;
  affiliate_id?: string | null;
  affiliate_tag?: string | null;
  api_key_env_name?: string | null;
  api_token_env_name?: string | null;
  commission_type?: string | null;
  payout_method?: string | null;
  minimum_payout?: string | null;
  payment_cycle?: string | null;
  notes?: string | null;
  integration_mode: ConnectorMode;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AffiliateChecklistItem {
  id: string;
  item_name: string;
  category: string;
  status: AffiliateChecklistStatus;
  notes?: string | null;
  required_for: string;
  created_at: string;
  updated_at: string;
}

export interface AffiliateLinkResult {
  original_url: string;
  affiliate_url: string;
  tracking_id?: string | null;
  marketplace: string;
  mode: ConnectorMode;
  generated_at: string;
  warning?: string | null;
}

export interface BuyLinkResolution {
  success: boolean;
  clicked_url: string;
  original_url: string;
  affiliate_url?: string | null;
  affiliate_network?: string | null;
  marketplace: string;
  mode: ConnectorMode | string;
  reason: string;
  warning?: string | null;
}

export interface AffiliateLinkRecord {
  id: string;
  marketplace: string;
  original_url: string;
  affiliate_network: "Amazon Associates" | "EarnKaro" | "Flipkart Affiliate" | "Other" | string;
  affiliate_url?: string | null;
  affiliate_tag?: string | null;
  product_title?: string | null;
  product_id?: string | null;
  candidate_id?: string | null;
  status: "active" | "missing" | "broken" | "disabled" | string;
  notes?: string | null;
  created_at: string;
  updated_at: string;
}

export interface OutboundClick {
  id: string;
  trace_id?: string | null;
  user_id?: string | null;
  session_id?: string | null;
  product_id: string;
  offer_id?: string | null;
  candidate_id?: string | null;
  marketplace: string;
  original_url: string;
  affiliate_url?: string | null;
  clicked_url: string;
  affiliate_network?: string | null;
  tracking_id?: string | null;
  campaign_id?: string | null;
  source_page: string;
  clicked_at: string;
  user_agent_hash: string;
  referrer?: string | null;
  ip_hash: string;
  conversion_status: "unknown" | "clicked" | "converted" | "not_converted" | "expired";
}

export interface CompliancePage {
  id: string;
  page_slug: string;
  title: string;
  status: string;
  last_reviewed_at: string;
  content_version: string;
  content: string;
}

export interface ContactMessage {
  id: string;
  name: string;
  email: string;
  subject: string;
  message: string;
  category: string;
  status: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: "bearer";
}

export interface IntegrationModeRow {
  id: string;
  marketplace: string;
  status: string;
  mode: ConnectorMode;
  auth_type: string;
  rate_limit_per_minute: number;
  supports_pincode: boolean;
  supports_affiliate: boolean;
  requires_partner_access: boolean;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}
