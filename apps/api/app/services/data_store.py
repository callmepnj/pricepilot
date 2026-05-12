from __future__ import annotations

import hashlib
import uuid
from collections import Counter
from datetime import UTC, datetime
from statistics import mean
from typing import Any

from app.schemas.common import (
    AffiliateChecklistItem,
    AffiliateLinkRecord,
    AffiliateProgram,
    AgentStep,
    AgentTrace,
    BotConfig,
    BotRun,
    CompliancePage,
    ConnectorCall,
    MarketplaceOffer,
    OutboundClick,
    ProductSummary,
    SavedProductItem,
)
from app.services.mock_catalog import seed_catalog
from app.services.search_quality import product_accuracy_validator


DISCLOSURES = [
    "Prices may change.",
    "Availability may change.",
    "Delivery time may change.",
    "Final details must be verified on the marketplace listing.",
    "Some links may be affiliate links.",
    "Mock/demo data may be shown in development or unsupported connector modes.",
]


class InMemoryStore:
    def __init__(self) -> None:
        self.storage_mode = "in_memory"
        self.connector_configs = self._seed_connector_configs()
        self.affiliate_programs = self._seed_affiliate_programs()
        self.affiliate_checklist = self._seed_affiliate_checklist()
        self.compliance_pages = self._seed_compliance_pages()
        self.ai_bots = self._seed_bots()
        self.catalog = self._build_catalog()
        self.alerts: list[dict[str, Any]] = []
        self.saved_products: list[SavedProductItem] = []
        self.search_history: list[dict[str, Any]] = []
        self.agent_traces: dict[str, AgentTrace] = {}
        self.outbound_clicks: list[OutboundClick] = []
        self.affiliate_links: list[AffiliateLinkRecord] = self._seed_affiliate_links()
        self.agent_affiliate_logs: list[dict[str, Any]] = []
        self.price_snapshots: list[dict[str, Any]] = []
        self.search_quality_events: list[dict[str, Any]] = []
        self.contact_messages: list[dict[str, Any]] = []
        self.bot_runs: list[BotRun] = []

    def _build_catalog(self) -> dict[str, ProductSummary]:
        products: dict[str, ProductSummary] = {}
        now = datetime.now(UTC)
        for raw in seed_catalog():
            offers: list[MarketplaceOffer] = []
            for marketplace, price, mrp, rating, review_count, seller, seller_rating, trust, delivery in raw["offers"]:
                offer_id = f"offer-{raw['id']}-{marketplace}"
                mode = self.connector_configs.get(marketplace, {}).get("mode", "mock")
                offer = MarketplaceOffer(
                        id=offer_id,
                        product_id=raw["id"],
                        marketplace=marketplace,
                        marketplace_product_id=f"{marketplace}-{raw['id']}",
                        title_on_marketplace=raw["canonical_title"],
                        product_url=self._product_url(marketplace, raw["id"], raw["canonical_title"]),
                        affiliate_url=None,
                        price=price,
                        mrp=mrp,
                        discount_amount=mrp - price,
                        discount_percentage=round(((mrp - price) / mrp) * 100, 2),
                        rating=rating,
                        review_count=review_count,
                        seller_name=seller,
                        seller_rating=seller_rating,
                        seller_trust_score=trust,
                        availability="in_stock",
                        stock_status="In stock" if marketplace != "zepto" else "Low stock",
                        delivery_time=delivery,
                        delivery_fee=0,
                        return_policy="7-day return" if raw["category"] != "Grocery" else "No returns unless damaged",
                        warranty="1 year manufacturer warranty" if raw["category"] == "Electronics" else "N/A",
                        pincode=None,
                        currency="INR",
                        last_checked_at=now,
                        data_source=mode,
                        last_updated_label="Updated a few minutes ago",
                        is_demo_data=True,
                        sponsored=False,
                    )
                offers.append(product_accuracy_validator.enrich_offer(offer))
            best_offer = min(offers, key=lambda offer: offer.price)
            products[raw["id"]] = ProductSummary(
                id=raw["id"],
                canonical_title=raw["canonical_title"],
                brand=raw["brand"],
                model=raw["model"],
                category=raw["category"],
                subcategory=raw["subcategory"],
                description=raw["description"],
                image_url=raw["image_url"],
                gallery_images=raw["gallery_images"],
                color=raw.get("color"),
                size=raw.get("size"),
                quantity=raw.get("quantity"),
                unit=raw.get("unit"),
                specifications=raw["specifications"],
                tags=raw["tags"],
                best_offer=best_offer,
                offers=offers,
                price_history=raw["price_history"],
                review_insights=raw["review_insights"],
                similar_product_ids=raw["similar_product_ids"],
                alternative_product_ids=raw["alternative_product_ids"],
                ai_summary=raw["review_insights"].summary,
                disclosures=DISCLOSURES,
            )
        return products

    def _product_url(self, marketplace: str, product_id: str, title: str) -> str:
        slugs = "".join(char.lower() if char.isalnum() else "-" for char in title).strip("-")
        amazon_asins = {
            "prod-iphone-15-128-black": "B0CHX1W1XY",
            "prod-samsung-s24": "B0CQYMMP94",
            "prod-macbook-air-m2": "B0B3C2R8MP",
            "prod-headphones": "B09GFPVD9Y",
            "prod-smartwatch": "B0B7WZ1G5K",
        }
        marketplace_urls = {
            "amazon": f"https://www.amazon.in/dp/{amazon_asins.get(product_id, 'B0CHX1W1XY')}",
            "flipkart": f"https://www.flipkart.com/{slugs}/p/{product_id}",
            "myntra": f"https://www.myntra.com/{slugs}/{product_id}",
            "ajio": f"https://www.ajio.com/{slugs}/p/{product_id}",
            "jiomart": f"https://www.jiomart.com/p/{slugs}/{product_id}",
            "reliance_digital": f"https://www.reliancedigital.in/{slugs}/p/{product_id}",
            "croma": f"https://www.croma.com/{slugs}/p/{product_id}",
            "nykaa": f"https://www.nykaa.com/{slugs}/p/{product_id}",
            "bigbasket": f"https://www.bigbasket.com/pd/{product_id}/{slugs}/",
            "blinkit": f"https://blinkit.com/prn/{slugs}/prid/{product_id}",
            "zepto": f"https://www.zeptonow.com/pn/{slugs}/pvid/{product_id}",
        }
        return marketplace_urls.get(marketplace, f"https://example.com/{marketplace}/{product_id}")

    def _seed_connector_configs(self) -> dict[str, dict[str, Any]]:
        base = {
            "amazon": {"mode": "amazon_associates", "supports_pincode": False, "supports_affiliate": True},
            "flipkart": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "myntra": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "ajio": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "tatacliq": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "croma": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "reliance_digital": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "nykaa": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "meesho": {"mode": "earnkaro_manual", "supports_pincode": False, "supports_affiliate": True},
            "jiomart": {"mode": "earnkaro_manual", "supports_pincode": True, "supports_affiliate": True},
            "bigbasket": {"mode": "earnkaro_manual", "supports_pincode": True, "supports_affiliate": True},
            "blinkit": {"mode": "earnkaro_manual", "supports_pincode": True, "supports_affiliate": True},
            "zepto": {"mode": "earnkaro_manual", "supports_pincode": True, "supports_affiliate": True},
            "swiggy_instamart": {"mode": "earnkaro_manual", "supports_pincode": True, "supports_affiliate": True},
            "local_store": {"mode": "merchant_upload", "supports_pincode": True, "supports_affiliate": False},
        }
        now = datetime.now(UTC).isoformat()
        return {
            marketplace: {
                "id": str(uuid.uuid4()),
                "marketplace": marketplace,
                "status": "active" if config["mode"] != "disabled" else "disabled",
                "mode": config["mode"],
                "auth_type": config["mode"],
                "rate_limit_per_minute": 30,
                "supports_pincode": config["supports_pincode"],
                "supports_affiliate": config["supports_affiliate"],
                "requires_partner_access": config["mode"] in {"partner_feed", "licensed_provider"},
                "enabled": config["mode"] != "disabled",
                "created_at": now,
                "updated_at": now,
            }
            for marketplace, config in base.items()
        }

    def _seed_affiliate_programs(self) -> list[AffiliateProgram]:
        now = datetime.now(UTC).isoformat()
        seeds = [
            ("Amazon Associates", "amazon"),
            ("Flipkart Affiliate", "flipkart"),
            ("Cuelinks", "network"),
            ("Admitad", "network"),
            ("vCommission", "network"),
        ]
        return [
            AffiliateProgram(
                id=str(uuid.uuid4()),
                program_name=name,
                marketplace=marketplace,
                website_url="https://example.com/program",
                application_status="not_applied",
                integration_mode="no_affiliate",
                is_active=False,
                created_at=now,
                updated_at=now,
            )
            for name, marketplace in seeds
        ]

    def _seed_affiliate_links(self) -> list[AffiliateLinkRecord]:
        now = datetime.now(UTC).isoformat()
        seeds = [
            (
                "flipkart",
                self._product_url("flipkart", "prod-iphone-15-128-black", "Apple iPhone 15 128GB Black"),
                "https://fktr.in/ktOtSBV",
                "Apple iPhone 15 128GB Black",
                "prod-iphone-15-128-black",
            ),
            (
                "ajio",
                self._product_url("ajio", "prod-womens-kurti", "Anouk Women Printed Kurti"),
                "https://aijio.in/Vzc9rtr",
                "Anouk Women Printed Kurti",
                "prod-womens-kurti",
            ),
            (
                "myntra",
                self._product_url("myntra", "prod-nike-pegasus", "Nike Revolution Running Shoes"),
                "https://myntr.it/4s6cxln",
                "Nike Revolution Running Shoes",
                "prod-nike-pegasus",
            ),
        ]
        return [
            AffiliateLinkRecord(
                id=str(uuid.uuid4()),
                marketplace=marketplace,
                original_url=original_url,
                affiliate_network="EarnKaro",
                affiliate_url=affiliate_url,
                affiliate_tag=None,
                product_title=product_title,
                product_id=product_id,
                candidate_id=None,
                status="active",
                notes="Seeded from manually generated EarnKaro profit link for MVP testing.",
                created_at=now,
                updated_at=now,
            )
            for marketplace, original_url, affiliate_url, product_title, product_id in seeds
        ]

    def _seed_affiliate_checklist(self) -> list[AffiliateChecklistItem]:
        now = datetime.now(UTC).isoformat()
        items = [
            ("PAN card ready", "identity"),
            ("Bank account ready", "banking"),
            ("IFSC ready", "banking"),
            ("Website live", "site"),
            ("Privacy Policy live", "legal"),
            ("Terms and Conditions live", "legal"),
            ("Affiliate Disclosure live", "legal"),
            ("Contact page live", "site"),
            ("Data Source Disclaimer live", "legal"),
            ("GSTIN if applicable", "business"),
            ("Brand email ready", "communications"),
            ("Traffic source written", "application"),
            ("About page live", "site"),
        ]
        return [
            AffiliateChecklistItem(
                id=str(uuid.uuid4()),
                item_name=name,
                category=category,
                status="completed" if "live" in name.lower() else "pending",
                notes=None,
                required_for="india_affiliate_applications",
                created_at=now,
                updated_at=now,
            )
            for name, category in items
        ]

    def _seed_compliance_pages(self) -> dict[str, CompliancePage]:
        now = datetime.now(UTC).isoformat()
        page_map = {
            "privacy-policy": (
                "Privacy Policy",
                "DealLens AI / PricePro may store search history, uploaded image metadata, saved products, price alerts, outbound click telemetry with hashed identifiers, contact submissions, and agent trace diagnostics needed to operate the MVP. We avoid unnecessary sensitive-data storage and do not sell personal data.",
            ),
            "terms-and-conditions": (
                "Terms and Conditions",
                "DealLens AI / PricePro is a product discovery and comparison platform, not the seller or checkout provider. Final price, availability, warranty, and return terms must be verified on the marketplace listing before purchase. AI summaries are informational and not guarantees.",
            ),
            "affiliate-disclosure": (
                "Affiliate Disclosure",
                "Some outbound links may be affiliate links. Many connectors in this MVP currently run in mock or no-affiliate mode, so not every click is commissionable. Sponsored placements, when present, should be labeled clearly.",
            ),
            "data-source-disclaimer": (
                "Data Source Disclaimer",
                "Product data may come from official APIs, affiliate APIs, partner feeds, merchant uploads, manual imports, licensed providers, or demo/mock data. Prices, ratings, stock, and delivery may change, and demo results must not be treated as live seller quotes.",
            ),
            "about": (
                "About DealLens AI",
                "DealLens AI / PricePro is building an advanced AI shopping search experience for comparing products across supported marketplaces, mock connectors, partner feeds, and merchant uploads.",
            ),
            "contact": (
                "Contact DealLens AI",
                "Reach out for partnerships, affiliate readiness questions, compliance requests, or product support. Do not send payment data, bank documents, or API secrets through the MVP contact form.",
            ),
        }
        return {
            slug: CompliancePage(
                id=str(uuid.uuid4()),
                page_slug=slug,
                title=title,
                status="published",
                last_reviewed_at=now,
                content_version="v1",
                content=content,
            )
            for slug, (title, content) in page_map.items()
        }

    def _seed_bots(self) -> dict[str, BotConfig]:
        now = datetime.now(UTC).isoformat()
        specs = [
            ("MainShoppingBrainBot", "deterministic", None),
            ("QueryUnderstandingBot", "full_ai", None),
            ("MarketplacePlannerBot", "deterministic", None),
            ("AmazonBot", "deterministic", "amazon"),
            ("FlipkartBot", "deterministic", "flipkart"),
            ("MyntraBot", "deterministic", "myntra"),
            ("AjioBot", "deterministic", "ajio"),
            ("CromaBot", "deterministic", "croma"),
            ("NykaaBot", "deterministic", "nykaa"),
            ("JioMartBot", "deterministic", "jiomart"),
            ("BigBasketBot", "deterministic", "bigbasket"),
            ("BlinkitBot", "deterministic", "blinkit"),
            ("ZeptoBot", "deterministic", "zepto"),
            ("ProductNormalizerBot", "ai_assisted", None),
            ("DeduplicationBot", "ai_assisted", None),
            ("DealScoringBot", "deterministic", None),
            ("PriceIntelligenceBot", "deterministic", None),
            ("ReviewSummaryBot", "full_ai", None),
            ("RecommendationBot", "full_ai", None),
            ("AgentStateRecorderBot", "deterministic", None),
        ]
        return {
            name: BotConfig(
                id=str(uuid.uuid4()),
                name=name,
                bot_type=bot_type,  # type: ignore[arg-type]
                marketplace=marketplace,
                enabled=True,
                model_name="gpt-4.1-mini" if bot_type != "deterministic" else None,
                max_tokens=500 if bot_type != "deterministic" else None,
                timeout_ms=2500 if bot_type == "deterministic" else 4000,
                retry_count=1,
                fallback_strategy="return-safe-default",
                avg_latency_ms=0,
                success_rate=100.0,
                error_rate=0.0,
                llm_token_usage=0,
                estimated_cost=0.0,
                last_run=now,
                fallback_count=0,
            )
            for name, bot_type, marketplace in specs
        }

    def list_products(self) -> list[ProductSummary]:
        return list(self.catalog.values())

    def get_product(self, product_id: str) -> ProductSummary | None:
        return self.catalog.get(product_id)

    def get_offer(self, offer_id: str) -> MarketplaceOffer | None:
        for product in self.catalog.values():
            for offer in product.offers:
                if offer.id == offer_id:
                    return offer
        return None

    def save_alert(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC).isoformat()
        alert = {
            "id": str(uuid.uuid4()),
            "user_id": payload.get("user_id"),
            "product_id": payload["product_id"],
            "target_price": payload["target_price"],
            "email": payload.get("email"),
            "phone": payload.get("phone"),
            "notification_type": payload["notification_type"],
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        self.alerts.append(alert)
        return alert

    def remove_alert(self, alert_id: str) -> None:
        self.alerts = [alert for alert in self.alerts if alert["id"] != alert_id]

    def save_product(self, product_id: str, user_id: str | None = None) -> SavedProductItem:
        existing = next((item for item in self.saved_products if item.product_id == product_id and item.user_id == user_id), None)
        if existing:
            return existing
        item = SavedProductItem(id=str(uuid.uuid4()), user_id=user_id, product_id=product_id, created_at=datetime.now(UTC).isoformat())
        self.saved_products.append(item)
        return item

    def remove_saved_product(self, saved_id: str) -> None:
        self.saved_products = [item for item in self.saved_products if item.id != saved_id]

    def record_search_history(self, item: dict[str, Any]) -> None:
        self.search_history.insert(0, item)

    def record_search_quality(self, trace_id: str, query: str, decisions: list[dict[str, Any]], latency_ms: int) -> None:
        accepted = [item for item in decisions if not item.get("rejection_reason")]
        self.search_quality_events.insert(
            0,
            {
                "trace_id": trace_id,
                "query": query,
                "candidate_count": len(decisions),
                "accepted_count": len(accepted),
                "rejected_count": len(decisions) - len(accepted),
                "low_confidence_count": len([item for item in decisions if item.get("accuracy_score", 0) < 0.55]),
                "missing_image_count": len([item for item in decisions if item.get("image_fallback_used")]),
                "invalid_url_count": len([item for item in decisions if not item.get("reasons", {}).get("marketplace_url_valid", True)]),
                "average_accuracy": round(mean([item.get("accuracy_score", 0) for item in decisions]) if decisions else 0, 4),
                "latency_ms": latency_ms,
                "created_at": datetime.now(UTC).isoformat(),
            },
        )

    def search_quality_summary(self) -> dict[str, Any]:
        events = self.search_quality_events
        return {
            "total_searches": len(self.search_history),
            "quality_events": len(events),
            "missing_price_count": len([snapshot for snapshot in self.price_snapshots if snapshot.get("price") is None]),
            "missing_image_count": sum(event["missing_image_count"] for event in events),
            "invalid_url_count": sum(event["invalid_url_count"] for event in events),
            "low_confidence_result_count": sum(event["low_confidence_count"] for event in events),
            "rejected_result_count": sum(event["rejected_count"] for event in events),
            "average_accuracy": round(mean([event["average_accuracy"] for event in events]) if events else 0, 4),
            "average_latency_ms": round(mean([event["latency_ms"] for event in events]) if events else 0, 2),
            "marketplace_errors": len([run for run in self.bot_runs if run.status in {"error", "fallback"}]),
            "top_failing_queries": events[:10],
            "source_distribution": Counter(snapshot.get("price_source", "unknown") for snapshot in self.price_snapshots),
            "verified_price_count": len([snapshot for snapshot in self.price_snapshots if snapshot.get("price_verified")]),
            "unverified_price_count": len([snapshot for snapshot in self.price_snapshots if not snapshot.get("price_verified")]),
        }

    def record_price_snapshot(self, product: ProductSummary, offer: MarketplaceOffer) -> None:
        if offer.price is None:
            return
        now = datetime.now(UTC)
        duplicate = next(
            (
                snapshot
                for snapshot in self.price_snapshots
                if snapshot["offer_id"] == offer.id
                and snapshot["price"] == offer.price
                and (now - datetime.fromisoformat(snapshot["captured_at"].replace("Z", "+00:00"))).total_seconds() < 300
            ),
            None,
        )
        if duplicate:
            return
        self.price_snapshots.insert(
            0,
            {
                "id": str(uuid.uuid4()),
                "product_id": product.id,
                "group_id": product.id,
                "offer_id": offer.id,
                "marketplace": offer.marketplace,
                "price": offer.price,
                "mrp": offer.mrp,
                "price_verified": offer.price_verified,
                "price_source": offer.verification_source,
                "currency": offer.currency,
                "captured_at": now.isoformat(),
            },
        )

    def record_price_snapshots_for_products(self, products: list[ProductSummary]) -> None:
        for product in products:
            for offer in product.offers:
                self.record_price_snapshot(product, offer)

    def price_history_for_group(self, group_id: str) -> dict[str, Any] | None:
        product = self.get_product(group_id)
        if not product:
            return None
        snapshots = [snapshot for snapshot in self.price_snapshots if snapshot["group_id"] == group_id]
        if not snapshots:
            for offer in product.offers:
                for point in product.price_history:
                    snapshots.append(
                        {
                            "id": str(uuid.uuid4()),
                            "product_id": product.id,
                            "group_id": group_id,
                            "offer_id": offer.id,
                            "marketplace": offer.marketplace,
                            "price": point.price,
                            "mrp": point.mrp,
                            "price_verified": False,
                            "price_source": "mock_search",
                            "currency": offer.currency,
                            "captured_at": point.captured_at.isoformat(),
                        }
                    )
        prices = [snapshot["price"] for snapshot in snapshots if snapshot.get("price") is not None]
        series = []
        for marketplace in sorted({snapshot["marketplace"] for snapshot in snapshots}):
            points = sorted(
                [snapshot for snapshot in snapshots if snapshot["marketplace"] == marketplace],
                key=lambda item: item["captured_at"],
            )
            series.append(
                {
                    "marketplace": marketplace,
                    "points": [
                        {
                            "price": point["price"],
                            "price_verified": point["price_verified"],
                            "price_source": point["price_source"],
                            "captured_at": point["captured_at"],
                        }
                        for point in points
                    ],
                }
            )
        lowest = min(prices) if prices else None
        highest = max(prices) if prices else None
        average = round(mean(prices), 2) if prices else None
        drop = round(((highest - lowest) / highest) * 100, 2) if prices and highest else 0
        return {
            "success": True,
            "group_id": group_id,
            "canonical_title": product.canonical_title,
            "marketplaces": [item["marketplace"] for item in series],
            "series": series,
            "lowest_price": lowest,
            "highest_price": highest,
            "average_price": average,
            "price_drop_percentage": drop,
            "disclaimer": "Price history is based on available snapshots. Final price is confirmed on seller website.",
            "is_demo_history": not any(snapshot.get("price_verified") for snapshot in snapshots),
        }
        self.search_history = self.search_history[:50]

    def create_trace(self, query: str, query_type: str, pincode: str | None = None, image_url: str | None = None) -> AgentTrace:
        trace = AgentTrace(
            id=str(uuid.uuid4()),
            query=query,
            query_type=query_type,
            pincode=pincode,
            image_url=image_url,
            user_id="demo-user",
            session_id="demo-session",
            status="running",
            final_result_count=0,
            started_at=datetime.now(UTC),
            total_latency_ms=0,
        )
        self.agent_traces[trace.id] = trace
        return trace

    def add_step(self, trace_id: str, step) -> None:
        self.agent_traces[trace_id].steps.append(step)

    def add_connector_call(self, trace_id: str, call: ConnectorCall) -> None:
        self.agent_traces[trace_id].connector_calls.append(call)

    def add_bot_run(self, trace_id: str, run: BotRun) -> None:
        self.agent_traces[trace_id].bot_runs.append(run)
        self.bot_runs.append(run)
        config = self.ai_bots.get(run.bot_name)
        if config:
            relevant = [item for item in self.bot_runs if item.bot_name == run.bot_name]
            config.avg_latency_ms = int(mean([item.latency_ms for item in relevant]))
            success = [item for item in relevant if item.status == "success" or item.status == "completed"]
            config.success_rate = round((len(success) / len(relevant)) * 100, 2)
            config.error_rate = round(100 - config.success_rate, 2)
            config.llm_token_usage = sum(item.tokens_used or 0 for item in relevant)
            config.estimated_cost = round(sum(item.cost_estimate or 0 for item in relevant), 6)
            config.last_run = run.created_at.isoformat()
            if run.status == "fallback":
                config.fallback_count += 1

    def complete_trace(self, trace_id: str, result_count: int, error_message: str | None = None) -> None:
        trace = self.agent_traces[trace_id]
        trace.status = "failed" if error_message else "completed"
        trace.final_result_count = result_count
        trace.completed_at = datetime.now(UTC)
        trace.total_latency_ms = int((trace.completed_at - trace.started_at).total_seconds() * 1000)
        trace.error_message = error_message

    def list_traces(self) -> list[AgentTrace]:
        return sorted(self.agent_traces.values(), key=lambda trace: trace.started_at, reverse=True)

    def get_trace(self, trace_id: str) -> AgentTrace | None:
        return self.agent_traces.get(trace_id)

    def connector_health(self) -> list[dict[str, Any]]:
        return [
            {
                "marketplace": name,
                "status": "mock" if config["mode"] == "mock" else "ready",
                "mode": config["mode"],
                "supports_pincode": config["supports_pincode"],
                "supports_affiliate": config["supports_affiliate"],
                "rate_limit_per_minute": config["rate_limit_per_minute"],
                "avg_latency_ms": 90 if name in {"amazon", "flipkart", "myntra"} else 120,
                "freshness": "Fresh within 15 minutes",
                "data_source_mode": config["mode"],
                "storage_mode": self.storage_mode,
            }
            for name, config in self.connector_configs.items()
        ]

    def most_searched(self) -> list[dict[str, Any]]:
        counts = Counter(item["query"] for item in self.search_history)
        return [{"query": query, "count": count} for query, count in counts.most_common(5)]

    def biggest_price_drops(self) -> list[dict[str, Any]]:
        drops = []
        for product in self.catalog.values():
            current = min(offer.price for offer in product.offers)
            highest = max(point.price for point in product.price_history)
            drops.append(
                {
                    "product_id": product.id,
                    "title": product.canonical_title,
                    "drop_percentage": round(((highest - current) / highest) * 100, 2),
                }
            )
        return sorted(drops, key=lambda item: item["drop_percentage"], reverse=True)[:5]

    def list_bots(self) -> list[BotConfig]:
        return list(self.ai_bots.values())

    def update_bot(self, bot_name: str, payload: dict[str, Any]) -> BotConfig:
        config = self.ai_bots[bot_name]
        for key, value in payload.items():
            if value is not None and hasattr(config, key):
                setattr(config, key, value)
        return config

    def update_integration_mode(self, marketplace: str, payload: dict[str, Any]) -> dict[str, Any]:
        config = self.connector_configs[marketplace]
        config["mode"] = payload["mode"]
        config["enabled"] = payload.get("enabled", True)
        config["status"] = "active" if config["enabled"] else "disabled"
        config["updated_at"] = datetime.now(UTC).isoformat()
        return config

    def list_bot_runs(self) -> list[BotRun]:
        return sorted(self.bot_runs, key=lambda item: item.created_at, reverse=True)

    def record_outbound_click(self, payload: dict[str, Any], ip: str | None, user_agent: str | None) -> OutboundClick:
        click = OutboundClick(
            id=str(uuid.uuid4()),
            trace_id=payload.get("trace_id"),
            user_id=payload.get("user_id"),
            session_id=payload.get("session_id"),
            product_id=payload["product_id"],
            offer_id=payload.get("offer_id") or payload.get("candidate_id"),
            candidate_id=payload.get("candidate_id") or payload.get("offer_id"),
            marketplace=payload["marketplace"],
            original_url=payload["original_url"],
            affiliate_url=payload.get("affiliate_url"),
            clicked_url=payload.get("clicked_url") or payload.get("affiliate_url") or payload["original_url"],
            affiliate_network=payload.get("affiliate_network"),
            tracking_id=payload.get("tracking_id"),
            campaign_id=payload.get("campaign_id"),
            source_page=payload["source_page"],
            clicked_at=datetime.now(UTC).isoformat(),
            user_agent_hash=self._hash_value(user_agent or "unknown"),
            referrer=payload.get("referrer"),
            ip_hash=self._hash_value(ip or "unknown"),
            conversion_status="clicked",
        )
        self.outbound_clicks.insert(0, click)
        if click.trace_id:
            self.add_affiliate_log(
                click.trace_id,
                {
                    "step_name": "OutboundClickRecorded",
                    "marketplace": click.marketplace,
                    "product_id": click.product_id,
                    "offer_id": click.offer_id,
                    "candidate_id": click.candidate_id,
                    "mode": "outbound_click",
                    "original_url": click.original_url,
                    "affiliate_url": click.affiliate_url,
                    "clicked_url": click.clicked_url,
                    "affiliate_network": click.affiliate_network,
                    "status": "success",
                    "warning": None,
                    "error_message": None,
                },
            )
        return click

    def _hash_value(self, value: str) -> str:
        return hashlib.sha256(value.encode("utf-8")).hexdigest()

    def add_contact_message(self, payload: dict[str, Any]) -> dict[str, Any]:
        sanitized = {key: str(value).replace("<", "&lt;").replace(">", "&gt;") for key, value in payload.items()}
        item = {
            "id": str(uuid.uuid4()),
            "name": sanitized["name"],
            "email": sanitized["email"],
            "subject": sanitized["subject"],
            "message": sanitized["message"],
            "category": sanitized.get("category", "general"),
            "status": "new",
            "created_at": datetime.now(UTC).isoformat(),
        }
        self.contact_messages.insert(0, item)
        return item

    def list_saved_products(self) -> list[SavedProductItem]:
        return self.saved_products

    def list_compliance_pages(self) -> list[CompliancePage]:
        return list(self.compliance_pages.values())

    def get_compliance_page(self, slug: str) -> CompliancePage | None:
        return self.compliance_pages.get(slug)

    def update_compliance_page(self, slug: str, payload: dict[str, Any]) -> CompliancePage:
        page = self.compliance_pages[slug]
        if payload.get("status"):
            page.status = payload["status"]
        if payload.get("content"):
            page.content = payload["content"]
        if payload.get("content_version"):
            page.content_version = payload["content_version"]
        page.last_reviewed_at = datetime.now(UTC).isoformat()
        return page

    def update_checklist_item(self, checklist_id: str, status: str, notes: str | None = None) -> AffiliateChecklistItem:
        item = next(item for item in self.affiliate_checklist if item.id == checklist_id)
        item.status = status
        item.notes = notes
        item.updated_at = datetime.now(UTC).isoformat()
        return item

    def list_affiliate_links(self) -> list[AffiliateLinkRecord]:
        return sorted(self.affiliate_links, key=lambda item: item.updated_at, reverse=True)

    def create_affiliate_link(self, payload: dict[str, Any]) -> AffiliateLinkRecord:
        now = datetime.now(UTC).isoformat()
        item = AffiliateLinkRecord(
            id=str(uuid.uuid4()),
            marketplace=payload["marketplace"],
            original_url=payload["original_url"],
            affiliate_network=payload["affiliate_network"],
            affiliate_url=payload.get("affiliate_url"),
            affiliate_tag=payload.get("affiliate_tag"),
            product_title=payload.get("product_title"),
            product_id=payload.get("product_id"),
            candidate_id=payload.get("candidate_id"),
            status=payload.get("status", "active"),
            notes=payload.get("notes"),
            created_at=now,
            updated_at=now,
        )
        self.affiliate_links.insert(0, item)
        return item

    def update_affiliate_link(self, link_id: str, payload: dict[str, Any]) -> AffiliateLinkRecord:
        item = next(link for link in self.affiliate_links if link.id == link_id)
        for key, value in payload.items():
            if value is not None and hasattr(item, key):
                setattr(item, key, value)
        item.updated_at = datetime.now(UTC).isoformat()
        return item

    def delete_affiliate_link(self, link_id: str) -> AffiliateLinkRecord:
        item = next(link for link in self.affiliate_links if link.id == link_id)
        item.status = "disabled"
        item.updated_at = datetime.now(UTC).isoformat()
        return item

    def find_affiliate_link(self, marketplace: str, original_url: str, affiliate_network: str | None = None) -> AffiliateLinkRecord | None:
        marketplace_key = marketplace.lower()
        for item in self.affiliate_links:
            if item.status != "active":
                continue
            if item.marketplace.lower() != marketplace_key:
                continue
            if item.original_url != original_url:
                continue
            if affiliate_network and item.affiliate_network.lower() != affiliate_network.lower():
                continue
            return item
        return None

    def add_affiliate_log(self, trace_id: str, record: dict[str, Any]) -> None:
        log = {
            "id": str(uuid.uuid4()),
            "trace_id": trace_id or None,
            "marketplace": record.get("marketplace"),
            "product_id": record.get("product_id"),
            "offer_id": record.get("offer_id") or record.get("candidate_id"),
            "candidate_id": record.get("candidate_id") or record.get("offer_id"),
            "mode": record.get("mode"),
            "original_url": record.get("original_url"),
            "affiliate_url": record.get("affiliate_url"),
            "clicked_url": record.get("clicked_url"),
            "affiliate_network": record.get("affiliate_network"),
            "status": record.get("status", "success"),
            "warning": record.get("warning"),
            "error_message": record.get("error_message"),
            "created_at": datetime.now(UTC).isoformat(),
        }
        self.agent_affiliate_logs.insert(0, log)
        trace = self.agent_traces.get(trace_id)
        if not trace:
            return
        trace.steps.append(
            AgentStep(
                id=str(uuid.uuid4()),
                trace_id=trace_id,
                agent_name="BuyLinkResolver",
                step_name=record.get("step_name", "AffiliateAction"),
                input_json={
                    "marketplace": record.get("marketplace"),
                    "product_id": record.get("product_id"),
                    "candidate_id": record.get("candidate_id") or record.get("offer_id"),
                    "original_url": record.get("original_url"),
                },
                output_json={
                    "affiliate_url": record.get("affiliate_url"),
                    "clicked_url": record.get("clicked_url"),
                    "affiliate_network": record.get("affiliate_network"),
                },
                decision_json={"mode": record.get("mode"), "status": record.get("status"), "warning": record.get("warning")},
                confidence=0.99,
                status=record.get("status", "success"),
                error_message=record.get("error_message"),
                latency_ms=0,
                created_at=datetime.now(UTC),
            )
        )


store = InMemoryStore()
