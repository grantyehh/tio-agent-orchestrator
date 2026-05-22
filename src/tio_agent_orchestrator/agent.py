from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .state import AgentState


@dataclass(frozen=True)
class AgentAction:
    tool_name: str
    request: dict[str, Any]


class ExecutionController:
    """Decides the next tool call from current orchestration state.

    This first version is rule-based so the controller is testable and safe.
    The class boundary is where an LLM planner can be introduced later.
    """

    def decide(self, state: AgentState) -> AgentAction | None:
        if state.tio_jsonld is None:
            if not state.nl:
                state.errors.append("Either NL or TIO JSON-LD input is required.")
                state.status = "rejected"
                return None
            return AgentAction("nl_to_tio", {"nl": state.nl})

        if state.service_intent is None:
            return AgentAction("tmf921_create_service_intent", {"tio_jsonld": state.tio_jsonld})

        if state.inventory is None:
            return AgentAction(
                "tmf638_resolve_inventory",
                {"service_intent": state.service_intent, "tio_jsonld": state.tio_jsonld},
            )

        if state.quality_objective is None:
            return AgentAction("tmf657_build_quality_objective", {"tio_jsonld": state.tio_jsonld})

        if state.service_test is None:
            return AgentAction(
                "tmf653_build_service_test",
                {"inventory": state.inventory, "quality_objective": state.quality_objective},
            )

        if state.resource_intent is None:
            return AgentAction(
                "tmf921_delegate_resource_intent",
                {
                    "service_intent": state.service_intent,
                    "inventory": state.inventory,
                    "quality_objective": state.quality_objective,
                    "service_test": state.service_test,
                },
            )

        if not state.netconfigs:
            return AgentAction("render_netconfig", {"resource_intent": state.resource_intent})

        state.status = "generated"
        return None

