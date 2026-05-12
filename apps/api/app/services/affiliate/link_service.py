from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from app.core.config import get_settings
from app.schemas.common import AffiliateLinkResult, BuyLinkResolution
from app.services.data_store import store


AMAZON_HOSTS = {"amazon.in", "www.amazon.in"}


def _validate_http_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Invalid URL")
    return parsed


class AmazonAffiliateLinkBuilder:
    def build(self, original_url: str, associate_tag: str | None) -> dict:
        parsed = _validate_http_url(original_url)
        host = parsed.netloc.lower()
        if host not in AMAZON_HOSTS:
            raise ValueError("URL is not an Amazon India URL")
        if not associate_tag:
            return {
                "original_url": original_url,
                "affiliate_url": original_url,
                "affiliate_network": "Amazon Associates",
                "tag_applied": False,
                "warning": "Amazon Associate tag missing; using original URL",
            }

        query_pairs = [(key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True) if key.lower() != "tag"]
        query_pairs.append(("tag", associate_tag))
        affiliate_url = urlunparse(parsed._replace(query=urlencode(query_pairs)))
        return {
            "original_url": original_url,
            "affiliate_url": affiliate_url,
            "affiliate_network": "Amazon Associates",
            "tag_applied": True,
            "warning": None,
        }


class EarnKaroManualLinkResolver:
    def resolve(self, marketplace: str, original_url: str) -> dict:
        record = store.find_affiliate_link(marketplace=marketplace, original_url=original_url, affiliate_network="EarnKaro")
        if record and record.affiliate_url:
            return {
                "original_url": original_url,
                "affiliate_url": record.affiliate_url,
                "affiliate_network": "EarnKaro",
                "found": True,
            }
        return {
            "original_url": original_url,
            "affiliate_url": original_url,
            "affiliate_network": "EarnKaro",
            "found": False,
        }


class BuyLinkResolver:
    def __init__(self) -> None:
        self.amazon_builder = AmazonAffiliateLinkBuilder()
        self.earnkaro_resolver = EarnKaroManualLinkResolver()

    def resolve(
        self,
        marketplace: str,
        original_url: str,
        product_id: str,
        candidate_id: str,
        source_page: str,
        trace_id: str | None = None,
    ) -> BuyLinkResolution:
        started_at = datetime.now(UTC)
        parsed = _validate_http_url(original_url)
        marketplace_key = marketplace.lower()
        config = store.connector_configs.get(marketplace_key, {})
        settings = get_settings()

        self._record_step(
            "AffiliateResolveStarted",
            trace_id,
            marketplace,
            product_id,
            candidate_id,
            original_url,
            None,
            None,
            config.get("mode", "no_affiliate"),
            "success",
            None,
            None,
        )
        self._record_step(
            "MarketplaceDetected",
            trace_id,
            marketplace,
            product_id,
            candidate_id,
            original_url,
            None,
            None,
            config.get("mode", "no_affiliate"),
            "success",
            f"Detected host {parsed.netloc.lower()}",
            None,
        )

        if not settings.affiliate_links_enabled or config.get("enabled") is False or config.get("mode") == "disabled":
            result = BuyLinkResolution(
                success=True,
                clicked_url=original_url,
                original_url=original_url,
                affiliate_url=None,
                affiliate_network=None,
                marketplace=marketplace,
                mode="disabled",
                reason="Affiliate links disabled; original seller URL used",
                warning="Affiliate mode disabled",
            )
            self._record_resolution("OriginalUrlFallback", trace_id, marketplace, product_id, candidate_id, result)
            return result

        if marketplace_key == "amazon" and parsed.netloc.lower() in AMAZON_HOSTS:
            built = self.amazon_builder.build(original_url, settings.amazon_associate_tag)
            result = BuyLinkResolution(
                success=True,
                clicked_url=built["affiliate_url"],
                original_url=original_url,
                affiliate_url=built["affiliate_url"] if built["tag_applied"] else None,
                affiliate_network="Amazon Associates",
                marketplace=marketplace,
                mode="amazon_associates",
                reason="Amazon India URL tagged with configured Associate Tag",
                warning=built["warning"],
            )
            self._record_resolution("AmazonTagApplied", trace_id, marketplace, product_id, candidate_id, result)
            return result

        active_link = store.find_affiliate_link(marketplace=marketplace, original_url=original_url)
        if active_link and active_link.affiliate_url:
            mode = "earnkaro_manual" if active_link.affiliate_network.lower() == "earnkaro" else "affiliate_only"
            result = BuyLinkResolution(
                success=True,
                clicked_url=active_link.affiliate_url,
                original_url=original_url,
                affiliate_url=active_link.affiliate_url,
                affiliate_network=active_link.affiliate_network,
                marketplace=marketplace,
                mode=mode,
                reason=f"Active {active_link.affiliate_network} affiliate URL found",
                warning=None,
            )
            self._record_resolution("EarnKaroLinkFound" if mode == "earnkaro_manual" else "AffiliateLinkFound", trace_id, marketplace, product_id, candidate_id, result)
            return result

        result = BuyLinkResolution(
            success=True,
            clicked_url=original_url,
            original_url=original_url,
            affiliate_url=None,
            affiliate_network=None,
            marketplace=marketplace,
            mode=config.get("mode", "no_affiliate") if config else "no_affiliate",
            reason="No active affiliate mapping found; original seller URL used",
            warning=None,
        )
        self._record_resolution("OriginalUrlFallback", trace_id, marketplace, product_id, candidate_id, result)
        self._record_step(
            "RedirectUrlGenerated",
            trace_id,
            marketplace,
            product_id,
            candidate_id,
            original_url,
            result.clicked_url,
            result.affiliate_network,
            result.mode,
            "success",
            f"Resolver latency {(datetime.now(UTC) - started_at).total_seconds() * 1000:.0f} ms",
            None,
        )
        return result

    def _record_resolution(
        self,
        step_name: str,
        trace_id: str | None,
        marketplace: str,
        product_id: str,
        candidate_id: str,
        result: BuyLinkResolution,
    ) -> None:
        self._record_step(
            step_name,
            trace_id,
            marketplace,
            product_id,
            candidate_id,
            result.original_url,
            result.clicked_url,
            result.affiliate_network,
            result.mode,
            "success",
            result.warning,
            None,
        )
        self._record_step(
            "RedirectUrlGenerated",
            trace_id,
            marketplace,
            product_id,
            candidate_id,
            result.original_url,
            result.clicked_url,
            result.affiliate_network,
            result.mode,
            "success",
            result.reason,
            None,
        )

    def _record_step(
        self,
        step_name: str,
        trace_id: str | None,
        marketplace: str,
        product_id: str,
        candidate_id: str,
        original_url: str,
        clicked_url: str | None,
        affiliate_network: str | None,
        mode: str,
        status: str,
        warning: str | None,
        error_message: str | None,
    ) -> None:
        store.add_affiliate_log(
            trace_id or "",
            {
                "step_name": step_name,
                "marketplace": marketplace,
                "product_id": product_id,
                "candidate_id": candidate_id,
                "offer_id": candidate_id,
                "mode": mode,
                "original_url": original_url,
                "affiliate_url": clicked_url,
                "clicked_url": clicked_url,
                "affiliate_network": affiliate_network,
                "status": status,
                "warning": warning,
                "error_message": error_message,
            },
        )


class AffiliateLinkService:
    def generate_link(
        self,
        marketplace: str,
        original_url: str,
        product_id: str,
        offer_id: str,
        source_page: str,
        trace_id: str | None = None,
        user_id: str | None = None,
        campaign_id: str | None = None,
    ) -> AffiliateLinkResult:
        parsed = _validate_http_url(original_url)
        config = store.connector_configs.get(marketplace)
        if not config or not config.get("enabled", False):
            return AffiliateLinkResult(
                original_url=original_url,
                affiliate_url=original_url,
                tracking_id=None,
                marketplace=marketplace,
                mode="disabled",
                generated_at=datetime.now(UTC).isoformat(),
                warning="Marketplace is disabled",
            )

        if marketplace.lower() == "amazon" and parsed.netloc.lower() in AMAZON_HOSTS:
            resolved = buy_link_resolver.resolve(
                marketplace=marketplace,
                original_url=original_url,
                product_id=product_id,
                candidate_id=offer_id,
                source_page=source_page,
                trace_id=trace_id,
            )
            return AffiliateLinkResult(
                original_url=original_url,
                affiliate_url=resolved.clicked_url,
                tracking_id=None,
                marketplace=marketplace,
                mode="amazon_associates",
                generated_at=datetime.now(UTC).isoformat(),
                warning=resolved.warning,
            )

        mode = config["mode"]
        tracking_id = None
        affiliate_url = original_url
        warning = None

        if mode in {"mock", "no_affiliate", "official_api"}:
            affiliate_url = original_url
        elif mode in {"affiliate_only", "affiliate_api"}:
            env_name = f"{marketplace.upper()}_AFFILIATE_TAG"
            tag = os.getenv(env_name) or os.getenv(f"{marketplace.upper()}_AFFILIATE_ID")
            if not tag:
                affiliate_url = original_url
                warning = "Affiliate ID missing, falling back to original URL"
            else:
                tracking_id = f"{marketplace}-{uuid.uuid4().hex[:10]}"
                query = dict(parse_qsl(parsed.query))
                query["aff"] = tag
                query["tid"] = tracking_id
                if campaign_id:
                    query["campaign"] = campaign_id
                affiliate_url = urlunparse(parsed._replace(query=urlencode(query)))
        else:
            warning = "Unsupported affiliate mode, falling back to original URL"

        result = AffiliateLinkResult(
            original_url=original_url,
            affiliate_url=affiliate_url,
            tracking_id=tracking_id,
            marketplace=marketplace,
            mode=mode,
            generated_at=datetime.now(UTC).isoformat(),
            warning=warning,
        )
        if trace_id:
            store.add_affiliate_log(
                trace_id,
                {
                    "marketplace": marketplace,
                    "product_id": product_id,
                    "offer_id": offer_id,
                    "mode": mode,
                    "original_url": original_url,
                    "affiliate_url": affiliate_url,
                    "status": "success",
                    "warning": warning,
                    "error_message": None,
                },
            )
        return result


amazon_affiliate_link_builder = AmazonAffiliateLinkBuilder()
earnkaro_manual_link_resolver = EarnKaroManualLinkResolver()
buy_link_resolver = BuyLinkResolver()
affiliate_link_service = AffiliateLinkService()
