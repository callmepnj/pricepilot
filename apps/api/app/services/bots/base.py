from __future__ import annotations

from abc import ABC, abstractmethod
from time import perf_counter
from typing import Any

from app.schemas.common import BotType
from app.services.agent_state.recorder import recorder


class ShoppingBot(ABC):
    name: str
    bot_type: BotType
    marketplace: str | None = None
    enabled: bool = True
    model_name: str | None = None
    max_tokens: int | None = None
    timeout_ms: int = 2500
    retry_count: int = 1
    fallback_strategy: str = "return-safe-default"

    def __init__(self, trace_id: str) -> None:
        self.trace_id = trace_id

    def validate_input(self, input_data: dict[str, Any]) -> None:
        return None

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        raise error

    def record_state(
        self,
        step_name: str,
        input_json: dict[str, Any],
        output_json: dict[str, Any],
        decision_json: dict[str, Any],
        confidence: float,
        status: str = "success",
        error_message: str | None = None,
        latency_ms: int = 0,
        tokens_used: int | None = None,
        cost_estimate: float | None = None,
    ) -> None:
        recorder.record_bot_run(
            trace_id=self.trace_id,
            bot_name=self.name,
            bot_type=self.bot_type,
            step_name=step_name,
            input_json=input_json,
            output_json=output_json,
            decision_json=decision_json,
            confidence=confidence,
            status=status,
            error_message=error_message,
            latency_ms=latency_ms,
            model_used=self.model_name,
            tokens_used=tokens_used,
            cost_estimate=cost_estimate,
        )

    async def run(self, input_data: dict[str, Any]) -> Any:
        started = perf_counter()
        try:
            self.validate_input(input_data)
            output = await self.execute(input_data)
            serialized_output = output if isinstance(output, dict) else {"result": str(output)}
            estimated_tokens = None
            estimated_cost = None
            if self.bot_type != "deterministic":
                estimated_tokens = max(50, int((len(str(input_data)) + len(str(serialized_output))) / 4))
                estimated_cost = round(estimated_tokens * 0.000002, 6)
            self.record_state(
                step_name="run",
                input_json=input_data,
                output_json=serialized_output,
                decision_json={"fallback_strategy": self.fallback_strategy},
                confidence=0.9,
                status="success",
                latency_ms=int((perf_counter() - started) * 1000),
                tokens_used=estimated_tokens,
                cost_estimate=estimated_cost,
            )
            return output
        except Exception as error:
            try:
                fallback_result = self.fallback(input_data, error)
                self.record_state(
                    step_name="run",
                    input_json=input_data,
                    output_json=fallback_result if isinstance(fallback_result, dict) else {"result": str(fallback_result)},
                    decision_json={"fallback_strategy": self.fallback_strategy},
                    confidence=0.6,
                    status="fallback",
                    error_message=str(error),
                    latency_ms=int((perf_counter() - started) * 1000),
                )
                return fallback_result
            except Exception:
                self.record_state(
                    step_name="run",
                    input_json=input_data,
                    output_json={},
                    decision_json={"fallback_strategy": self.fallback_strategy},
                    confidence=0.0,
                    status="error",
                    error_message=str(error),
                    latency_ms=int((perf_counter() - started) * 1000),
                )
                raise

    @abstractmethod
    async def execute(self, input_data: dict[str, Any]) -> Any:
        raise NotImplementedError
