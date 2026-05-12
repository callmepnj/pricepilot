import type {
  AffiliateChecklistItem,
  AffiliateLinkRecord,
  AffiliateLinkResult,
  AffiliateProgram,
  AgentTrace,
  AlertItem,
  AuthResponse,
  BotConfig,
  BotRun,
  BuyLinkResolution,
  CompareResponse,
  CompliancePage,
  ConnectorHealth,
  IntegrationModeRow,
  OutboundClick,
  ProductSummary,
  SavedProductItem,
  SearchRequest,
  SearchResponse
} from "@deallens/shared";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function handle<T>(input: RequestInfo | URL, init?: RequestInit): Promise<T> {
  const response = await fetch(input, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(init?.headers ?? {})
    },
    cache: "no-store"
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Request failed");
  }
  return response.json() as Promise<T>;
}

function adminHeaders(token: string) {
  return { Authorization: `Bearer ${token}` };
}

export async function searchProducts(payload: SearchRequest) {
  return handle<SearchResponse>(`${API_BASE}/api/search`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getProduct(productId: string) {
  return handle<ProductSummary>(`${API_BASE}/api/product/${productId}`);
}

export async function getPriceHistory(productId: string) {
  return handle<{
    product_id: string;
    current_price: number;
    lowest_price_7_days: number;
    lowest_price_30_days: number;
    lowest_price_90_days: number;
    average_price_30_days: number;
    highest_price_30_days: number;
    price_drop_percentage: number;
    price_volatility: number;
    is_good_time_to_buy: boolean;
    fake_discount_risk: string;
    recommendation: string;
    price_history: { captured_at: string; price: number; mrp: number }[];
    success?: boolean;
    group_id?: string;
    canonical_title?: string;
    marketplaces?: string[];
    series?: Array<{
      marketplace: string;
      points: Array<{ price: number; price_verified: boolean; price_source: string; captured_at: string }>;
    }>;
    lowest_price?: number | null;
    highest_price?: number | null;
    average_price?: number | null;
    is_demo_history?: boolean;
    disclaimer?: string;
  }>(`${API_BASE}/api/price-history/${productId}`);
}

export async function compareProducts(productIds: string[]) {
  return handle<CompareResponse>(`${API_BASE}/api/compare`, {
    method: "POST",
    body: JSON.stringify({ product_ids: productIds })
  });
}

export async function createAlert(payload: Record<string, unknown>) {
  return handle<AlertItem>(`${API_BASE}/api/alerts`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getAlerts() {
  return handle<AlertItem[]>(`${API_BASE}/api/alerts`);
}

export async function deleteAlert(alertId: string) {
  return handle<{ status: string; id: string }>(`${API_BASE}/api/alerts/${alertId}`, {
    method: "DELETE"
  });
}

export async function getSaved() {
  return handle<{ items: SavedProductItem[] }>(`${API_BASE}/api/saved`);
}

export async function saveProduct(productId: string) {
  return handle<SavedProductItem>(`${API_BASE}/api/saved`, {
    method: "POST",
    body: JSON.stringify({ product_id: productId })
  });
}

export async function deleteSaved(savedId: string) {
  return handle<{ status: string; id: string }>(`${API_BASE}/api/saved/${savedId}`, {
    method: "DELETE"
  });
}

export async function adminLogin(email: string, password: string) {
  return handle<AuthResponse>(`${API_BASE}/api/auth/admin/login`, {
    method: "POST",
    body: JSON.stringify({ email, password })
  });
}

export async function getAdminOverview(token: string) {
  return handle<{
    totals: Record<string, number>;
    connectors: ConnectorHealth[];
    most_searched: Array<Record<string, string | number>>;
    biggest_price_drops: Array<Record<string, string | number>>;
    recent_traces: AgentTrace[];
  }>(`${API_BASE}/api/admin/overview`, { headers: adminHeaders(token) });
}

export async function getAgentRuns(token: string) {
  return handle<{ traces: AgentTrace[] }>(`${API_BASE}/api/admin/agent-runs`, { headers: adminHeaders(token) });
}

export async function getAgentTrace(traceId: string) {
  return handle<AgentTrace>(`${API_BASE}/api/agent-state/${traceId}`);
}

export async function imageSearch(formData: FormData) {
  return handle<{
    detected_category: string;
    detected_brand: string | null;
    detected_text: string | null;
    similar_products: ProductSummary[];
    marketplace_results: ProductSummary[];
    confidence: number;
    agent_trace_id: string;
    disclosures: string[];
  }>(`${API_BASE}/api/image-search`, {
    method: "POST",
    body: formData
  });
}

export async function generateAffiliateLink(payload: Record<string, unknown>) {
  return handle<AffiliateLinkResult>(`${API_BASE}/api/affiliate/generate-link`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function resolveAffiliateLink(payload: Record<string, unknown>) {
  return handle<BuyLinkResolution>(`${API_BASE}/api/affiliate/resolve`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function recordOutboundClick(payload: Record<string, unknown>) {
  return handle<OutboundClick & { success: boolean; redirect_url: string }>(`${API_BASE}/api/outbound-click`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getBots(token: string) {
  return handle<{ bots: BotConfig[] }>(`${API_BASE}/api/admin/bots`, { headers: adminHeaders(token) });
}

export async function updateBot(token: string, botName: string, payload: Record<string, unknown>) {
  return handle<BotConfig>(`${API_BASE}/api/admin/bots/${botName}`, {
    method: "PATCH",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function getBotRuns(token: string) {
  return handle<{ traces: AgentTrace[]; bot_runs: BotRun[] }>(`${API_BASE}/api/admin/bot-runs`, { headers: adminHeaders(token) });
}

export async function getBotRunTrace(token: string, traceId: string) {
  return handle<AgentTrace>(`${API_BASE}/api/admin/bot-runs/${traceId}`, { headers: adminHeaders(token) });
}

export async function getAffiliateReadiness(token: string) {
  return handle<{ checklist: AffiliateChecklistItem[]; programs: AffiliateProgram[] }>(`${API_BASE}/api/admin/affiliate-readiness`, {
    headers: adminHeaders(token)
  });
}

export async function updateAffiliateChecklist(token: string, checklistId: string, payload: Record<string, unknown>) {
  return handle<AffiliateChecklistItem>(`${API_BASE}/api/admin/affiliate-readiness/${checklistId}`, {
    method: "PATCH",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function getAffiliatePrograms(token: string) {
  return handle<AffiliateProgram[]>(`${API_BASE}/api/admin/affiliate-programs`, { headers: adminHeaders(token) });
}

export async function getOutboundClicks(token: string) {
  return handle<{ clicks: OutboundClick[] }>(`${API_BASE}/api/admin/outbound-clicks`, { headers: adminHeaders(token) });
}

export async function getSearchQuality(token: string) {
  return handle<{
    total_searches: number;
    quality_events: number;
    missing_price_count: number;
    missing_image_count: number;
    invalid_url_count: number;
    low_confidence_result_count: number;
    rejected_result_count: number;
    average_accuracy: number;
    average_latency_ms: number;
    marketplace_errors: number;
    top_failing_queries: Array<Record<string, unknown>>;
    source_distribution: Record<string, number>;
    verified_price_count: number;
    unverified_price_count: number;
  }>(`${API_BASE}/api/admin/search-quality`, { headers: adminHeaders(token) });
}

export async function getAffiliateLinks(token: string) {
  return handle<{ links: AffiliateLinkRecord[] }>(`${API_BASE}/api/admin/affiliate-links`, { headers: adminHeaders(token) });
}

export async function createAffiliateLink(token: string, payload: Record<string, unknown>) {
  return handle<AffiliateLinkRecord>(`${API_BASE}/api/admin/affiliate-links`, {
    method: "POST",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function updateAffiliateLink(token: string, linkId: string, payload: Record<string, unknown>) {
  return handle<AffiliateLinkRecord>(`${API_BASE}/api/admin/affiliate-links/${linkId}`, {
    method: "PATCH",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function deleteAffiliateLink(token: string, linkId: string) {
  return handle<AffiliateLinkRecord>(`${API_BASE}/api/admin/affiliate-links/${linkId}`, {
    method: "DELETE",
    headers: adminHeaders(token)
  });
}

export async function testAffiliateLink(token: string, payload: Record<string, unknown>) {
  return handle<{ success: boolean; resolved_url: string; affiliate_network?: string | null; mode: string; warning?: string | null }>(
    `${API_BASE}/api/admin/affiliate-links/test`,
    {
      method: "POST",
      headers: adminHeaders(token),
      body: JSON.stringify(payload)
    }
  );
}

export async function getIntegrationModes(token: string) {
  return handle<IntegrationModeRow[]>(`${API_BASE}/api/admin/integration-modes`, { headers: adminHeaders(token) });
}

export async function updateIntegrationMode(token: string, marketplace: string, payload: Record<string, unknown>) {
  return handle<IntegrationModeRow>(`${API_BASE}/api/admin/integration-modes/${marketplace}`, {
    method: "PATCH",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function getCompliancePages() {
  return handle<{ pages: CompliancePage[] }>(`${API_BASE}/api/compliance/pages`);
}

export async function getCompliancePage(slug: string) {
  return handle<CompliancePage>(`${API_BASE}/api/compliance/pages/${slug}`);
}

export async function updateCompliancePage(token: string, slug: string, payload: Record<string, unknown>) {
  return handle<CompliancePage>(`${API_BASE}/api/admin/compliance/pages/${slug}`, {
    method: "PATCH",
    headers: adminHeaders(token),
    body: JSON.stringify(payload)
  });
}

export async function submitContact(payload: Record<string, unknown>) {
  return handle<Record<string, string>>(`${API_BASE}/api/contact`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}
