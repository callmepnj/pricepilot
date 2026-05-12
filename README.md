# DealLens AI

DealLens AI is an advanced AI shopping search engine MVP built to compare products across supported marketplaces using compliant connector modes, transparent bot orchestration, affiliate-safe outbound flows, and developer-visible agent traces.

Tagline:
`The AI Shopping Search Engine for Everything`

Core positioning:

- Search across supported products and categories
- Compare across supported marketplace results
- Buy smarter

The app avoids scraping, anti-bot bypassing, CAPTCHA bypassing, login-wall bypassing, private API abuse, and fake marketplace claims. MVP data runs in mock or no-affiliate mode by default.

## Stack

- Frontend: Next.js App Router, TypeScript, Tailwind CSS, Zustand, TanStack Query, Framer Motion, Recharts
- Backend: FastAPI, typed Python services, in-memory MVP repositories with PostgreSQL schema scaffolding, Redis/OpenSearch-ready config
- AI/Bot layer: deterministic, AI-assisted, and full-AI shopping bots with trace recording
- Infra: Docker Compose for `web`, `api`, `worker`, `postgres`, `redis`, and `opensearch`

## Monorepo

```text
apps/
  web/    Next.js frontend
  api/    FastAPI backend
packages/
  shared/ Shared TypeScript contracts
services/
  bots/
  agents/
  connectors/
  normalization/
  deduplication/
  deal-scoring/
  price-intelligence/
  affiliate/
  image-search/
  agent-state/
  compliance/
infrastructure/
docs/
```

## Architecture

High-level request flow:

1. User search or image upload enters the API.
2. `MainShoppingBrainBot` creates a trace and coordinates the run.
3. `QueryUnderstandingBot` parses product intent, brand, model, budget, color, quantity, and location needs.
4. `MarketplacePlannerBot` selects the correct marketplace bots for the category.
5. Deterministic marketplace bots query compliant mock/no-affiliate sources.
6. `ProductNormalizerBot` standardizes results.
7. `DeduplicationBot` groups equivalent products.
8. `DealScoringBot` ranks offers.
9. `RecommendationBot` explains the best surfaced result.
10. Agent state, bot runs, connector calls, and affiliate attempts are recorded.

See:

- [docs/architecture.md](docs/architecture.md)
- [docs/bot-architecture.md](docs/bot-architecture.md)
- [docs/agent-state.md](docs/agent-state.md)

## Bot architecture

Bot types:

- `deterministic`
  - API calls
  - connector execution
  - price calculations
  - affiliate URL generation
  - click tracking
  - state logging
- `ai_assisted`
  - normalization assistance
  - deduplication assistance
  - attribute cleanup
- `full_ai`
  - query understanding
  - recommendation explanation
  - review-style summaries

Current MVP bots include:

- `MainShoppingBrainBot`
- `QueryUnderstandingBot`
- `MarketplacePlannerBot`
- `AmazonBot`
- `FlipkartBot`
- `MyntraBot`
- `AjioBot`
- `CromaBot`
- `NykaaBot`
- `JioMartBot`
- `BigBasketBot`
- `BlinkitBot`
- `ZeptoBot`
- `ProductNormalizerBot`
- `DeduplicationBot`
- `DealScoringBot`
- `PriceIntelligenceBot`
- `RecommendationBot`
- `AgentStateRecorderBot`

## Connector modes

Supported connector/integration modes:

1. `mock`
2. `no_affiliate`
3. `affiliate_only`
4. `affiliate_api`
5. `official_api`
6. `partner_feed`
7. `merchant_upload`
8. `manual_csv`
9. `licensed_provider`
10. `disabled`

Mode resolution policy:

- Prefer `official_api` when available
- Otherwise prefer `affiliate_api`
- Then `affiliate_only`
- Then `partner_feed`
- Then `merchant_upload`
- Then `manual_csv`
- Fall back to `mock` only for development/demo

## Affiliate modes

### No-affiliate mode

- Uses normal outbound product URLs
- Does not claim tracking when no tag or ID exists
- Safe default for MVP

### Amazon Associates mode

- Set `AMAZON_ASSOCIATE_TAG=pricepilot05f-21` in `.env`.
- Amazon India URLs on `amazon.in` are resolved by `BuyLinkResolver`.
- The resolver preserves safe existing query params and adds or replaces `tag=pricepilot05f-21`.
- No Amazon PA API keys are required for this MVP link flow.
- Do not claim Amazon prices are verified unless an approved official API/feed provides that data.

### EarnKaro manual mode

- Set `EARNKARO_MODE=manual`.
- Create a Profit Link inside EarnKaro, then paste it into `/admin/affiliate-links`.
- Store the original seller URL and the EarnKaro Profit Link separately.
- Flipkart, Myntra, AJIO, JioMart, Reliance Digital, Croma, and other supported sellers use the manual EarnKaro URL only when an active mapping exists.
- If no mapping exists, the Buy button falls back to the original seller URL.

### Affiliate-only mode

- Uses stored/manual/feed product data
- Generates tracked links only when a configured marketplace/network rule is available

### Affiliate API mode

- Reserved for approved affiliate APIs and tokens
- Generates marketplace/network-compliant affiliate links

### Official API mode

- Uses official marketplace APIs without requiring affiliate linkage

## India affiliate readiness

MVP tracks checklist status only, not uploaded sensitive document files.

Tracked items include:

- PAN card readiness
- Bank account readiness
- IFSC readiness
- Website status
- Privacy Policy
- Terms and Conditions
- Affiliate Disclosure
- Data Source Disclaimer
- Contact page
- About page
- GSTIN if applicable
- Brand email readiness
- Traffic source write-up

See [docs/affiliate-setup.md](docs/affiliate-setup.md).

## Admin access

Demo admin credentials come from `.env`:

- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`

Default demo values are included in `.env.example`.

Admin pages:

- `/admin`
- `/admin/bots`
- `/admin/bot-runs`
- `/admin/bot-settings`
- `/admin/agent-state`
- `/admin/affiliate-readiness`
- `/admin/affiliate-programs`
- `/admin/affiliate-links`
- `/admin/outbound-clicks`
- `/admin/integration-modes`

## Local setup

1. Clone the repo.
2. Copy `.env.example` to `.env`.
3. Install frontend dependencies:

```bash
npm install
```

4. Install backend dependencies:

```bash
cd apps/api
pip install -r requirements.txt
```

5. Run the backend:

```bash
cd apps/api
uvicorn app.main:app --reload
```

6. Run the frontend:

```bash
cd apps/web
npm run dev
```

7. Open:

- App: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

## Docker

From `infrastructure/`:

```bash
docker compose up --build
```

Services included:

- `web`
- `api`
- `worker`
- `postgres`
- `redis`
- `opensearch`

## Database schema and migrations

This MVP uses an in-memory runtime store for portability, but the PostgreSQL bootstrap schema in [infrastructure/postgres/init.sql](infrastructure/postgres/init.sql) includes:

- products and marketplace offers
- price history
- saved products
- price alerts
- outbound clicks
- affiliate programs
- affiliate readiness checklist
- compliance pages
- ai bots and bot runs
- agent traces and agent steps

## Seed data

Seeded product categories include:

- mobiles
- laptops
- shoes
- fashion
- grocery
- beauty
- audio
- smartwatches
- refrigerators
- washing machines

## Tests

Backend:

```bash
cd apps/api
pytest
```

Frontend component tests:

```bash
npm run test:web
```

Frontend browser tests:

```bash
npm run test:e2e
```

Typecheck and production build:

```bash
npm run typecheck:web
npm run build:web
npm run lint:web
```

Root convenience scripts:

```bash
npm run test:api
npm run test
npm run lint
```

## How to add a marketplace bot

1. Add or adapt a connector in `apps/api/app/services/connectors`.
2. Add a deterministic marketplace bot wrapper in `apps/api/app/services/bots`.
3. Update `BOT_NAME_MAP` and planner rules in the bot orchestrator.
4. Add integration mode config and health metadata.
5. Add tests for pincode, fallback, and mode behavior.

## How to add an affiliate ID

1. Add `AMAZON_ASSOCIATE_TAG=pricepilot05f-21` for Amazon Associates India.
2. Add `AFFILIATE_LINKS_ENABLED=true` and `EARNKARO_MODE=manual`.
3. Use `/admin/affiliate-links` to paste EarnKaro manual Profit Links for Flipkart, Myntra, AJIO, JioMart, Reliance Digital, and similar sellers.
4. Test Amazon with `POST /api/admin/affiliate-links/test` and `https://www.amazon.in/dp/B0CHX1W1XY`.
5. Confirm outbound click logging in `/admin/outbound-clicks`.
6. Do not hardcode real API keys. Affiliate tags may appear in final outbound URLs, but configuration should be environment-based.

## How to disable a marketplace

Use `/admin/integration-modes` or patch:

`PATCH /api/admin/integration-modes/{marketplace}`

## Agent trace inspection

- Public trace viewer: `/agent-state?traceId=<trace-id>`
- Admin trace viewer: `/admin/agent-state?traceId=<trace-id>`

## Compliance rules

- No illegal scraping
- No anti-bot or CAPTCHA bypass
- No fake partnerships
- No fake affiliate claims
- No fake real-time pricing claims
- Disclosures appear on product/search/footer surfaces

See [docs/compliance.md](docs/compliance.md).

## Known limitations

- Runtime persistence is still in-memory for the MVP API unless you complete the PostgreSQL storage path
- Marketplace data is mock/no-affiliate by default and should not be treated as live marketplace coverage
- Quick-commerce and location-sensitive integrations require partner/feed approval and pincode-aware production data
- Affiliate monetization requires program approval, configured IDs/tags, and compliant link rules
- Real OCR, vector search, and official marketplace integrations are future phases unless you wire approved providers
- Voice search and barcode search remain clearly marked placeholders
