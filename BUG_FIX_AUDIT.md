# PricePilot / DealLens AI Bug-Fix Audit

Date: 2026-05-12

## Commands Run

- `npm run typecheck:web`: passed
- `npm run build:web`: passed
- `npm run test:web`: passed, 6 tests
- `npm run test:api`: passed, 48 tests
- `pytest` from `apps/api`: passed, 48 tests
- `npm run lint`: passed

## Working

- Next.js frontend builds and typechecks.
- FastAPI backend tests pass.
- Search API returns products, facets, traces, and ranked offers.
- Agent/bot runs are recorded for query understanding, marketplace planning, marketplace bots, normalization, deduplication, ranking, and recommendation.
- Amazon Associates link tagging works for `amazon.in` URLs with `tag=pricepilot05f-21`.
- EarnKaro manual affiliate links are supported when an admin-stored mapping exists.
- Outbound clicks are recorded with hashed IP/user-agent values.
- Product cards show image, match label, accuracy/similarity, price label, and final-price disclaimer.

## Broken Or Incomplete Before This Sprint

- Price history endpoint returned only seeded product history, not search-time snapshots.
- Search response did not expose a clean compatibility contract with `success`, `results`, `groups`, pagination, and `trace_id`.
- Multiple marketplace offers existed internally but were not exposed as explicit product groups.
- Admin search-quality page was missing.
- Search-quality metrics were not summarized for admins.
- Agent state recorded ranking but not enough grouped/search-quality summary fields for debugging.

## Priority Fixes

1. Preserve old `products` response while adding the new search contract fields.
2. Add product-group generation from normalized products/offers.
3. Store price snapshots during search for valid offer prices.
4. Return marketplace price-history series from `/api/price-history/{group_id}`.
5. Add admin search-quality API/page.
6. Keep affiliate resolver and buy-button flow stable.

## Mock Only / Not Production-Live

- Marketplace product/pricing data is still mock/demo unless later connected to approved APIs, partner feeds, merchant upload, or manual CSV.
- Price labels deliberately show `Demo price` or `Possible price` unless the source is approved/verified.
- Image URLs are placeholders or approved metadata/demo images.
- PostgreSQL schema exists, but runtime storage defaults to in-memory.

## Compliance Notes

- No scraping or anti-bot bypass is implemented.
- No final seller price is claimed as guaranteed.
- Product cards and footer disclose affiliate links and seller-site final confirmation.
