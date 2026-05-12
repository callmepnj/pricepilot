from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.core.config import get_settings
from app.schemas.common import AgentTrace, BotRun, OutboundClick, ProductSummary
from app.services.data_store import store


@dataclass
class ProductRepository:
    mode: str = "in_memory"

    def list(self) -> list[ProductSummary]:
        return store.list_products()

    def get(self, product_id: str) -> ProductSummary | None:
        return store.get_product(product_id)


@dataclass
class OfferRepository:
    mode: str = "in_memory"

    def get(self, offer_id: str):
        return store.get_offer(offer_id)


@dataclass
class SearchHistoryRepository:
    mode: str = "in_memory"

    def record(self, item: dict[str, Any]) -> None:
        store.record_search_history(item)


@dataclass
class AgentTraceRepository:
    mode: str = "in_memory"

    def create(self, query: str, query_type: str, pincode: str | None = None, image_url: str | None = None) -> AgentTrace:
        return store.create_trace(query=query, query_type=query_type, pincode=pincode, image_url=image_url)

    def get(self, trace_id: str) -> AgentTrace | None:
        return store.get_trace(trace_id)


@dataclass
class BotRunRepository:
    mode: str = "in_memory"

    def list(self) -> list[BotRun]:
        return store.list_bot_runs()


@dataclass
class AffiliateRepository:
    mode: str = "in_memory"

    def programs(self):
        return store.affiliate_programs

    def checklist(self):
        return store.affiliate_checklist


@dataclass
class OutboundClickRepository:
    mode: str = "in_memory"

    def list(self) -> list[OutboundClick]:
        return store.outbound_clicks


@dataclass
class AlertRepository:
    mode: str = "in_memory"

    def list(self):
        return store.alerts


@dataclass
class ComplianceRepository:
    mode: str = "in_memory"

    def list(self):
        return store.list_compliance_pages()


class RepositoryRegistry:
    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.products = ProductRepository(mode)
        self.offers = OfferRepository(mode)
        self.search_history = SearchHistoryRepository(mode)
        self.agent_traces = AgentTraceRepository(mode)
        self.bot_runs = BotRunRepository(mode)
        self.affiliate = AffiliateRepository(mode)
        self.outbound_clicks = OutboundClickRepository(mode)
        self.alerts = AlertRepository(mode)
        self.compliance = ComplianceRepository(mode)


repositories = RepositoryRegistry(get_settings().storage_mode)
