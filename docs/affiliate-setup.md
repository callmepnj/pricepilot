# Affiliate Setup

## Supported readiness tracking

- PAN status
- bank account readiness
- IFSC status
- website/legal page readiness
- traffic source explanation
- brand email readiness

## MVP rules

- Do not store sensitive document images
- Only store checklist status and notes
- Do not claim affiliate monetization without a configured tag or ID
- Do not claim marketplace endorsement or official partnership unless the approval actually exists
- Many MVP clicks may remain `no_affiliate` or `mock` until approvals are granted

## Modes

- `no_affiliate`: direct marketplace URL without commission tracking
- `amazon_associates`: Amazon India links are generated from `AMAZON_ASSOCIATE_TAG`
- `earnkaro_manual`: admin-pasted EarnKaro Profit Links are used when an active mapping exists
- `affiliate_only`: tagged URL from existing catalog/feed data
- `affiliate_api`: official affiliate API/token flow

## Amazon Associates India

Set:

```env
AMAZON_ASSOCIATE_TAG=pricepilot05f-21
AMAZON_ASSOCIATE_COUNTRY=IN
AMAZON_MARKETPLACE_DOMAIN=amazon.in
AFFILIATE_LINKS_ENABLED=true
```

The MVP does not require Amazon PA API keys. `BuyLinkResolver` accepts an Amazon India product URL, preserves safe query parameters, and adds or replaces the `tag` query parameter.

Example:

```text
https://www.amazon.in/dp/B0CHX1W1XY
https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21
```

## EarnKaro Manual Profit Links

Set:

```env
EARNKARO_MODE=manual
```

Create a Profit Link inside EarnKaro, then paste it in `/admin/affiliate-links` with the original seller URL. The system stores `original_url` and `affiliate_url` separately. It never generates EarnKaro links automatically unless a real approved API integration is added later.

Seeded MVP examples:

- Flipkart: `https://fktr.in/ktOtSBV`
- AJIO: `https://aijio.in/Vzc9rtr`
- Myntra: `https://myntr.it/4s6cxln`

If no active EarnKaro mapping exists, the Buy button falls back to the original seller URL.

## Click Tracking

Outbound clicks store hashed IP and hashed user-agent values only. Raw IP addresses and raw user agents are not persisted.
