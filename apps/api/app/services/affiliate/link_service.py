from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from app.schemas.common import AffiliateLinkResult
from app.services.data_store import store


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
        parsed = urlparse(original_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Invalid URL")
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


affiliate_link_service = AffiliateLinkService()
