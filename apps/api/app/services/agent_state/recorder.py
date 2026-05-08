from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from app.schemas.common import AgentStep, BotRun, ConnectorCall
from app.services.data_store import store


class AgentStateRecorder:
    def record_step(
        self,
        trace_id: str,
        agent_name: str,
        step_name: str,
        input_json: dict[str, Any],
        output_json: dict[str, Any],
        decision_json: dict[str, Any],
        confidence: float,
        status: str = "completed",
        error_message: str | None = None,
        latency_ms: int = 0,
    ) -> None:
        step = AgentStep(
            id=str(uuid.uuid4()),
            trace_id=trace_id,
            agent_name=agent_name,
            step_name=step_name,
            input_json=input_json,
            output_json=output_json,
            decision_json=decision_json,
            confidence=confidence,
            status=status,
            error_message=error_message,
            latency_ms=latency_ms,
            created_at=datetime.now(UTC),
        )
        store.add_step(trace_id, step)

    def record_connector_call(
        self,
        trace_id: str,
        connector_name: str,
        request_json: dict[str, Any],
        response_summary_json: dict[str, Any],
        status_code: int,
        latency_ms: int,
        error_message: str | None = None,
    ) -> None:
        call = ConnectorCall(
            id=str(uuid.uuid4()),
            trace_id=trace_id,
            connector_name=connector_name,
            request_json=request_json,
            response_summary_json=response_summary_json,
            status_code=status_code,
            error_message=error_message,
            latency_ms=latency_ms,
            created_at=datetime.now(UTC),
        )
        store.add_connector_call(trace_id, call)

    def record_bot_run(
        self,
        trace_id: str,
        bot_name: str,
        bot_type: str,
        step_name: str,
        input_json: dict[str, Any],
        output_json: dict[str, Any],
        decision_json: dict[str, Any],
        confidence: float,
        status: str = "success",
        error_message: str | None = None,
        latency_ms: int = 0,
        model_used: str | None = None,
        tokens_used: int | None = None,
        cost_estimate: float | None = None,
    ) -> None:
        run = BotRun(
            id=str(uuid.uuid4()),
            trace_id=trace_id,
            bot_name=bot_name,
            bot_type=bot_type,  # type: ignore[arg-type]
            step_name=step_name,
            input_json=input_json,
            output_json=output_json,
            decision_json=decision_json,
            confidence=confidence,
            status=status,
            error_message=error_message,
            latency_ms=latency_ms,
            model_used=model_used,
            tokens_used=tokens_used,
            cost_estimate=cost_estimate,
            created_at=datetime.now(UTC),
        )
        store.add_bot_run(trace_id, run)


recorder = AgentStateRecorder()
