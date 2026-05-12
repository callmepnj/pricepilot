CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  password_hash TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_sessions (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  session_token TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_active_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS products (
  id TEXT PRIMARY KEY,
  canonical_title TEXT NOT NULL,
  brand TEXT NOT NULL,
  model TEXT NOT NULL,
  category TEXT NOT NULL,
  subcategory TEXT NOT NULL,
  description TEXT NOT NULL,
  image_url TEXT NOT NULL,
  gallery_images JSONB NOT NULL DEFAULT '[]'::jsonb,
  gtin TEXT,
  ean TEXT,
  upc TEXT,
  sku TEXT,
  color TEXT,
  size TEXT,
  quantity TEXT,
  unit TEXT,
  specifications_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  normalized_specs_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  embedding_vector VECTOR(1536),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS marketplace_offers (
  id TEXT PRIMARY KEY,
  product_id TEXT REFERENCES products(id),
  marketplace TEXT NOT NULL,
  marketplace_product_id TEXT NOT NULL,
  title_on_marketplace TEXT NOT NULL,
  product_url TEXT NOT NULL,
  affiliate_url TEXT,
  price NUMERIC(12,2) NOT NULL,
  mrp NUMERIC(12,2) NOT NULL,
  discount_amount NUMERIC(12,2) NOT NULL,
  discount_percentage NUMERIC(8,2) NOT NULL,
  rating NUMERIC(4,2) NOT NULL,
  review_count INTEGER NOT NULL DEFAULT 0,
  seller_name TEXT NOT NULL,
  seller_rating NUMERIC(4,2) NOT NULL,
  seller_trust_score NUMERIC(5,2) NOT NULL,
  availability TEXT NOT NULL,
  stock_status TEXT NOT NULL,
  delivery_time TEXT NOT NULL,
  delivery_fee NUMERIC(12,2) NOT NULL DEFAULT 0,
  return_policy TEXT NOT NULL,
  warranty TEXT NOT NULL,
  pincode TEXT,
  currency TEXT NOT NULL DEFAULT 'INR',
  last_checked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_history (
  id UUID PRIMARY KEY,
  product_id TEXT REFERENCES products(id),
  offer_id TEXT REFERENCES marketplace_offers(id),
  marketplace TEXT NOT NULL,
  price NUMERIC(12,2) NOT NULL,
  mrp NUMERIC(12,2) NOT NULL,
  discount_percentage NUMERIC(8,2) NOT NULL,
  pincode TEXT,
  captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS product_reviews (
  id UUID PRIMARY KEY,
  product_id TEXT REFERENCES products(id),
  marketplace TEXT NOT NULL,
  rating NUMERIC(4,2) NOT NULL,
  review_text TEXT,
  review_summary TEXT,
  pros_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  cons_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS saved_products (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  product_id TEXT REFERENCES products(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS search_history (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  query TEXT NOT NULL,
  normalized_query_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  image_url TEXT,
  pincode TEXT,
  result_count INTEGER NOT NULL DEFAULT 0,
  trace_id UUID,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_alerts (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  product_id TEXT REFERENCES products(id),
  target_price NUMERIC(12,2) NOT NULL,
  email TEXT,
  phone TEXT,
  notification_type TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS outbound_clicks (
  id UUID PRIMARY KEY,
  trace_id UUID,
  user_id UUID REFERENCES users(id),
  session_id UUID,
  product_id TEXT REFERENCES products(id),
  offer_id TEXT REFERENCES marketplace_offers(id),
  candidate_id TEXT,
  marketplace TEXT NOT NULL,
  original_url TEXT,
  affiliate_url TEXT,
  clicked_url TEXT,
  affiliate_network TEXT,
  tracking_id TEXT,
  campaign_id TEXT,
  source_page TEXT,
  clicked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS user_agent_hash TEXT;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS referrer TEXT;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS ip_hash TEXT;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS conversion_status TEXT DEFAULT 'unknown';
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS trace_id UUID;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS candidate_id TEXT;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS clicked_url TEXT;
ALTER TABLE outbound_clicks ADD COLUMN IF NOT EXISTS affiliate_network TEXT;

CREATE TABLE IF NOT EXISTS connector_configs (
  id UUID PRIMARY KEY,
  marketplace TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL,
  mode TEXT NOT NULL,
  auth_type TEXT NOT NULL,
  rate_limit_per_minute INTEGER NOT NULL,
  supports_pincode BOOLEAN NOT NULL DEFAULT FALSE,
  supports_affiliate BOOLEAN NOT NULL DEFAULT TRUE,
  requires_partner_access BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS connector_logs (
  id UUID PRIMARY KEY,
  marketplace TEXT NOT NULL,
  trace_id UUID,
  status TEXT NOT NULL,
  latency_ms INTEGER NOT NULL,
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_traces (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  session_id UUID,
  query TEXT NOT NULL,
  query_type TEXT NOT NULL,
  image_url TEXT,
  pincode TEXT,
  status TEXT NOT NULL,
  final_result_count INTEGER NOT NULL DEFAULT 0,
  started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  completed_at TIMESTAMPTZ,
  total_latency_ms INTEGER NOT NULL DEFAULT 0,
  error_message TEXT
);

CREATE TABLE IF NOT EXISTS agent_steps (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  agent_name TEXT NOT NULL,
  step_name TEXT NOT NULL,
  input_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  output_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  decision_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  confidence NUMERIC(5,2) NOT NULL,
  status TEXT NOT NULL,
  error_message TEXT,
  latency_ms INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_memory (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  memory_type TEXT NOT NULL,
  key TEXT NOT NULL,
  value_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  importance NUMERIC(5,2) NOT NULL DEFAULT 0,
  expires_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_connector_calls (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  connector_name TEXT NOT NULL,
  request_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  response_summary_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  status_code INTEGER NOT NULL,
  error_message TEXT,
  latency_ms INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_deduplication_decisions (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  product_a_id TEXT NOT NULL,
  product_b_id TEXT NOT NULL,
  confidence NUMERIC(5,2) NOT NULL,
  matched_fields JSONB NOT NULL DEFAULT '[]'::jsonb,
  decision TEXT NOT NULL,
  explanation TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_deal_score_logs (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  product_id TEXT REFERENCES products(id),
  offer_id TEXT REFERENCES marketplace_offers(id),
  price_score NUMERIC(5,2) NOT NULL,
  rating_score NUMERIC(5,2) NOT NULL,
  delivery_score NUMERIC(5,2) NOT NULL,
  seller_score NUMERIC(5,2) NOT NULL,
  return_policy_score NUMERIC(5,2) NOT NULL,
  warranty_score NUMERIC(5,2) NOT NULL,
  price_history_score NUMERIC(5,2) NOT NULL,
  final_score NUMERIC(5,2) NOT NULL,
  explanation TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS affiliate_programs (
  id UUID PRIMARY KEY,
  program_name TEXT NOT NULL,
  marketplace TEXT NOT NULL,
  website_url TEXT NOT NULL,
  application_status TEXT NOT NULL,
  application_date TIMESTAMPTZ,
  approval_date TIMESTAMPTZ,
  rejection_reason TEXT,
  affiliate_id TEXT,
  affiliate_tag TEXT,
  api_key_env_name TEXT,
  api_token_env_name TEXT,
  commission_type TEXT,
  payout_method TEXT,
  minimum_payout TEXT,
  payment_cycle TEXT,
  notes TEXT,
  integration_mode TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS affiliate_readiness_checklist (
  id UUID PRIMARY KEY,
  item_name TEXT NOT NULL,
  category TEXT NOT NULL,
  status TEXT NOT NULL,
  notes TEXT,
  required_for TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS affiliate_link_rules (
  id UUID PRIMARY KEY,
  marketplace TEXT NOT NULL,
  rule_name TEXT NOT NULL,
  url_pattern TEXT NOT NULL,
  affiliate_param_name TEXT NOT NULL,
  affiliate_param_value_env TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS affiliate_links (
  id UUID PRIMARY KEY,
  marketplace TEXT NOT NULL,
  original_url TEXT NOT NULL,
  affiliate_network TEXT NOT NULL,
  affiliate_url TEXT,
  affiliate_tag TEXT,
  product_title TEXT,
  product_id TEXT,
  candidate_id TEXT,
  status TEXT NOT NULL DEFAULT 'active',
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS compliance_pages (
  id UUID PRIMARY KEY,
  page_slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  status TEXT NOT NULL,
  last_reviewed_at TIMESTAMPTZ,
  content_version TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS contact_messages (
  id UUID PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  subject TEXT NOT NULL,
  message TEXT NOT NULL,
  category TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_bots (
  id UUID PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  bot_type TEXT NOT NULL,
  marketplace TEXT,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  model_name TEXT,
  max_tokens INTEGER,
  timeout_ms INTEGER NOT NULL,
  retry_count INTEGER NOT NULL DEFAULT 1,
  fallback_strategy TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot_runs (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  bot_name TEXT NOT NULL,
  bot_type TEXT NOT NULL,
  step_name TEXT NOT NULL,
  input_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  output_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  decision_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  confidence NUMERIC(5,2) NOT NULL,
  status TEXT NOT NULL,
  error_message TEXT,
  latency_ms INTEGER NOT NULL DEFAULT 0,
  model_used TEXT,
  tokens_used INTEGER,
  cost_estimate NUMERIC(12,6),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot_marketplace_results (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  bot_name TEXT NOT NULL,
  marketplace TEXT NOT NULL,
  mode TEXT NOT NULL,
  raw_result_count INTEGER NOT NULL DEFAULT 0,
  normalized_result_count INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL,
  error_message TEXT,
  latency_ms INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot_cost_logs (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  bot_name TEXT NOT NULL,
  model_used TEXT NOT NULL,
  prompt_tokens INTEGER NOT NULL DEFAULT 0,
  completion_tokens INTEGER NOT NULL DEFAULT 0,
  total_tokens INTEGER NOT NULL DEFAULT 0,
  cost_estimate NUMERIC(12,6) NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_affiliate_logs (
  id UUID PRIMARY KEY,
  trace_id UUID REFERENCES agent_traces(id),
  marketplace TEXT NOT NULL,
  product_id TEXT NOT NULL,
  offer_id TEXT NOT NULL,
  candidate_id TEXT,
  mode TEXT NOT NULL,
  original_url TEXT NOT NULL,
  affiliate_url TEXT,
  clicked_url TEXT,
  affiliate_network TEXT,
  status TEXT NOT NULL,
  warning TEXT,
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
ALTER TABLE agent_affiliate_logs ADD COLUMN IF NOT EXISTS candidate_id TEXT;
ALTER TABLE agent_affiliate_logs ADD COLUMN IF NOT EXISTS clicked_url TEXT;
ALTER TABLE agent_affiliate_logs ADD COLUMN IF NOT EXISTS affiliate_network TEXT;

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category, subcategory);
CREATE INDEX IF NOT EXISTS idx_products_brand_model ON products(brand, model);
CREATE INDEX IF NOT EXISTS idx_marketplace_offers_product_marketplace ON marketplace_offers(product_id, marketplace);
CREATE INDEX IF NOT EXISTS idx_price_history_product_captured ON price_history(product_id, captured_at DESC);
CREATE INDEX IF NOT EXISTS idx_search_history_user_created ON search_history(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_agent_steps_trace ON agent_steps(trace_id, created_at);
CREATE INDEX IF NOT EXISTS idx_agent_connector_calls_trace ON agent_connector_calls(trace_id, created_at);
CREATE INDEX IF NOT EXISTS idx_affiliate_links_marketplace_url ON affiliate_links(marketplace, original_url);
CREATE INDEX IF NOT EXISTS idx_outbound_clicks_product_marketplace ON outbound_clicks(product_id, marketplace);
CREATE INDEX IF NOT EXISTS idx_agent_affiliate_logs_trace ON agent_affiliate_logs(trace_id, created_at);
