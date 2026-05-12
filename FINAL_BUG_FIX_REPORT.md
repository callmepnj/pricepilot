# PricePilot / DealLens AI Final Bug-Fix Report

Date: 2026-05-12

## Overall Status

- MVP status: demo-ready with mock/demo marketplace data clearly labeled.
- Backend status: stable, tested, and serving grouped offers, search-quality metadata, price snapshots, affiliate resolution, and agent traces.
- Frontend status: builds cleanly and renders search/product/admin pages with safer fallbacks.
- Production data status: not live-marketplace verified yet. Real accuracy requires official APIs, affiliate APIs, partner feeds, merchant upload, or approved manual CSV.

## Bugs Found

- `/api/search` did not expose a full result contract with `success`, `trace_id`, `results`, `groups`, pagination, and disclaimer fields.
- Multiple offers existed internally but were not exposed as explicit grouped marketplace offers.
- Price history endpoint relied only on seeded product history and did not store search-time snapshots.
- Admin search-quality page and summary API were missing.
- Product detail offer rows did not include per-offer buy buttons or price verification labels.
- Product cards did not show offer count or direct compare-prices path.
- Runtime API can become stale after code changes unless restarted.

## Bugs Fixed

- Added backward-compatible search response fields: `success`, `query`, `mode`, `trace_id`, `results`, `groups`, `total_results`, `page`, `limit`, `total_pages`, `sort`, and `disclaimer`.
- Added product grouping response with `group_id`, canonical title, best offer, lowest/highest price, offer count, marketplaces, and offer rows.
- Added search-time price snapshots with duplicate-snapshot skipping.
- Updated `/api/price-history/{group_id}` to return marketplace `series`, lowest/highest/average price, drop percentage, demo-history label, and disclaimer.
- Added `/api/admin/search-quality` and `/admin/search-quality`.
- Added product-detail image fallback, per-offer buy buttons, price labels, and marketplace series badges.
- Kept Amazon Associates and EarnKaro manual flows working through the central `BuyLinkResolver`.
- Preserved agent/bot logs for accuracy validation, ranking reasons, affiliate resolution, and outbound clicks.

## Tests Run

- `npm run typecheck:web`: passed
- `npm run build:web`: passed
- `npm run test:web`: passed, 6 tests
- `npm run test:api`: passed, 52 tests
- `pytest` from `apps/api`: passed, 52 tests
- `npm run lint`: passed

## Features Confirmed Working

- Search for `iPhone 15 128GB black` returns grouped offers.
- Grouped iPhone result includes Amazon, Flipkart, Croma, and Reliance Digital offers.
- Lowest price sort returns the lowest valid offer first.
- Flipkart EarnKaro seeded manual link resolves to `https://fktr.in/ktOtSBV`.
- Amazon URLs resolve with `tag=pricepilot05f-21`.
- Price-history endpoint returns marketplace series after search snapshots exist.
- Product cards and product detail show demo/unverified price labels and final seller-site disclaimer.
- Admin search-quality page builds and is routable.

## Still Mock Only

- Marketplace prices, ratings, stock, delivery, descriptions, and most images are demo/mock unless sourced later from approved integrations.
- Price history is based on seeded demo history and in-memory search snapshots.
- Runtime persistence is in-memory by default.
- No real checkout is implemented; Buy buttons redirect to seller/affiliate URLs.

## Real API Requirements

- Amazon PA API or approved product feed for verified Amazon prices/images.
- Flipkart/Myntra/AJIO/JioMart/Reliance approved API/feed or manual CSV for verified prices/images.
- Quick-commerce partner feeds for location-aware pricing and stock.
- EarnKaro remains manual unless approved API credentials are provided.
- PostgreSQL/Redis/OpenSearch production wiring should be enabled before production launch.

## Commands To Run Locally

```bash
npm install
npm run typecheck:web
npm run build:web
npm run test:web
npm run test:api
cd apps/api && pytest
npm run lint
```

Run servers:

```bash
cd apps/api
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
python worker.py

cd apps/web
npm run dev
```

## Pages / APIs Tested

- `POST /api/search`
- `GET /api/price-history/prod-iphone-15-128-black`
- `POST /api/affiliate/resolve`
- `POST /api/outbound-click`
- `GET /api/admin/search-quality`
- `/search`
- `/product/[id]`
- `/admin/search-quality`
- `/admin/affiliate-links`

## Remaining Limitations

- Live web discovery is not implemented because scraping and bypassing marketplace protections is disallowed.
- Search quality is deterministic and mock-data based; it improves ranking honesty but does not make mock data live-accurate.
- Product images use allowed placeholders/demo URLs unless a future approved source provides images.
- Some admin pages are dashboard-level MVP pages rather than full operational consoles.
