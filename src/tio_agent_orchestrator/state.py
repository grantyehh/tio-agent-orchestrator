from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TraceStep:
    step: int
    tool_name: str
    request: dict[str, Any]
    result: dict[str, Any]
    reason: str = ""
    controller: str = "rule"


@dataclass
class AgentState:
    nl: str | None = None
    tio_jsonld: dict[str, Any] | None = None
    service_intent: dict[str, Any] | None = None
    inventory: dict[str, Any] | None = None
    quality_objective: dict[str, Any] | None = None
    service_test: dict[str, Any] | None = None
    resource_intent: dict[str, Any] | None = None
    netconfigs: dict[str, str] = field(default_factory=dict)
    status: str = "running"
    trace: list[TraceStep] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def record(
        self,
        tool_name: str,
        request: dict[str, Any],
        result: dict[str, Any],
        *,
        reason: str = "",
        controller: str = "rule",
    ) -> None:
        self.trace.append(
            TraceStep(
                step=len(self.trace) + 1,
                tool_name=tool_name,
                request=request,
                result=result,
                reason=reason,
                controller=controller,
            )
        )


@dataclass(frozen=True)
class AgentRunResult:
    status: str
    tio_jsonld: dict[str, Any] | None
    service_intent: dict[str, Any] | None
    inventory: dict[str, Any] | None
    quality_objective: dict[str, Any] | None
    service_test: dict[str, Any] | None
    resource_intent: dict[str, Any] | None
    netconfigs: dict[str, str]
    trace: list[TraceStep]
    errors: list[str]

    @classmethod
    def from_state(cls, state: AgentState) -> "AgentRunResult":
        return cls(
            status=state.status,
            tio_jsonld=state.tio_jsonld,
            service_intent=state.service_intent,
            inventory=state.inventory,
            quality_objective=state.quality_objective,
            service_test=state.service_test,
            resource_intent=state.resource_intent,
            netconfigs=dict(state.netconfigs),
            trace=list(state.trace),
            errors=list(state.errors),
        )
