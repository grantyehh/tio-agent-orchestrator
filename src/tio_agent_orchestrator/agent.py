from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .llm import DecisionProvider
from .state import AgentState


@dataclass(frozen=True)
class AgentAction:
    tool_name: str
    request: dict[str, Any]
    reason: str = ""
    controller: str = "rule"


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
            return _build_action("nl_to_tio", state, controller="rule")

        if state.service_intent is None:
            return _build_action("tmf921_create_service_intent", state, controller="rule")

        if state.inventory is None:
            return _build_action("tmf638_resolve_inventory", state, controller="rule")

        if state.quality_objective is None:
            return _build_action("tmf657_build_quality_objective", state, controller="rule")

        if state.service_test is None:
            return _build_action("tmf653_build_service_test", state, controller="rule")

        if state.resource_intent is None:
            return _build_action("tmf921_delegate_resource_intent", state, controller="rule")

        if not state.netconfigs:
            return _build_action("render_netconfig", state, controller="rule")

        state.status = "generated"
        return None


class LLMExecutionController:
    def __init__(self, provider: DecisionProvider) -> None:
        self.provider = provider

    def decide(self, state: AgentState) -> AgentAction | None:
        if state.netconfigs:
            state.status = "generated"
            return None

        available_tools = _available_tools_for_state(state)
        if not available_tools:
            state.errors.append("No valid next tools are available for the current state.")
            state.status = "rejected"
            return None

        decision = self.provider.choose_action(_decision_prompt(state, available_tools))
        tool_name = decision["tool_name"]
        if tool_name not in available_tools:
            state.errors.append(f"LLM selected unavailable tool: {tool_name}")
            state.status = "rejected"
            return None

        return _build_action(
            tool_name,
            state,
            reason=decision.get("reason", ""),
            controller="llm",
        )


def _available_tools_for_state(state: AgentState) -> list[str]:
    if state.tio_jsonld is None:
        return ["nl_to_tio"] if state.nl else []
    if state.service_intent is None:
        return ["tmf921_create_service_intent"]
    if state.inventory is None:
        return ["tmf638_resolve_inventory"]
    if state.quality_objective is None:
        return ["tmf657_build_quality_objective"]
    if state.service_test is None:
        return ["tmf653_build_service_test"]
    if state.resource_intent is None:
        return ["tmf921_delegate_resource_intent"]
    if not state.netconfigs:
        return ["render_netconfig"]
    return []


def _decision_prompt(state: AgentState, available_tools: list[str]) -> dict[str, Any]:
    return {
        "goal": "Drive NL/TIO through TMF-style tools and finish with generated netconfig.",
        "available_tools": available_tools,
        "state": {
            "has_nl": state.nl is not None,
            "has_tio_jsonld": state.tio_jsonld is not None,
            "has_service_intent": state.service_intent is not None,
            "has_inventory": state.inventory is not None,
            "has_quality_objective": state.quality_objective is not None,
            "has_service_test": state.service_test is not None,
            "has_resource_intent": state.resource_intent is not None,
            "has_netconfigs": bool(state.netconfigs),
            "last_tool": state.trace[-1].tool_name if state.trace else None,
            "errors": state.errors,
        },
        "tool_policy": {
            "nl_to_tio": "Use first when only natural language is available.",
            "tmf921_create_service_intent": "Register structured TIO as service-layer intent.",
            "tmf638_resolve_inventory": "Resolve active service and attachment points.",
            "tmf657_build_quality_objective": "Extract SLA objective and threshold.",
            "tmf653_build_service_test": "Build service test context for validation.",
            "tmf921_delegate_resource_intent": "Delegate feasible service intent to resource domain.",
            "render_netconfig": "Render candidate per-node network configuration.",
        },
    }


def _build_action(
    tool_name: str,
    state: AgentState,
    *,
    reason: str = "",
    controller: str,
) -> AgentAction:
    if tool_name == "nl_to_tio":
        return AgentAction(tool_name, {"nl": state.nl}, reason=reason, controller=controller)
    if tool_name == "tmf921_create_service_intent":
        return AgentAction(tool_name, {"tio_jsonld": state.tio_jsonld}, reason=reason, controller=controller)
    if tool_name == "tmf638_resolve_inventory":
        return AgentAction(
            tool_name,
            {"service_intent": state.service_intent, "tio_jsonld": state.tio_jsonld},
            reason=reason,
            controller=controller,
        )
    if tool_name == "tmf657_build_quality_objective":
        return AgentAction(tool_name, {"tio_jsonld": state.tio_jsonld}, reason=reason, controller=controller)
    if tool_name == "tmf653_build_service_test":
        return AgentAction(
            tool_name,
            {"inventory": state.inventory, "quality_objective": state.quality_objective},
            reason=reason,
            controller=controller,
        )
    if tool_name == "tmf921_delegate_resource_intent":
        return AgentAction(
            tool_name,
            {
                "service_intent": state.service_intent,
                "inventory": state.inventory,
                "quality_objective": state.quality_objective,
                "service_test": state.service_test,
            },
            reason=reason,
            controller=controller,
        )
    if tool_name == "render_netconfig":
        return AgentAction(tool_name, {"resource_intent": state.resource_intent}, reason=reason, controller=controller)
    raise ValueError(f"Unsupported tool: {tool_name}")
