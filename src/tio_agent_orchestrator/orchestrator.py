from __future__ import annotations

from typing import Any

from .agent import ExecutionController
from .state import AgentRunResult, AgentState
from .tools import DEFAULT_TOOLS, Tool


def run_agentic_flow(
    *,
    nl: str | None = None,
    tio_jsonld: dict[str, Any] | None = None,
    max_steps: int = 12,
    tools: dict[str, Tool] | None = None,
    controller: ExecutionController | None = None,
) -> AgentRunResult:
    state = AgentState(nl=nl, tio_jsonld=tio_jsonld)
    tool_registry = tools or DEFAULT_TOOLS
    active_controller = controller or ExecutionController()

    for _ in range(max_steps):
        action = active_controller.decide(state)
        if action is None:
            break
        if action.tool_name not in tool_registry:
            state.errors.append(f"Unknown tool: {action.tool_name}")
            state.status = "rejected"
            break

        result = tool_registry[action.tool_name](action.request)
        _apply_result(state, action.tool_name, result)
        state.record(
            action.tool_name,
            action.request,
            result,
            reason=action.reason,
            controller=action.controller,
        )

        if state.status in {"generated", "rejected"}:
            break
    else:
        state.status = "rejected"
        state.errors.append(f"Agent exceeded max_steps={max_steps}.")

    if state.status == "running" and state.netconfigs:
        state.status = "generated"

    return AgentRunResult.from_state(state)


def _apply_result(state: AgentState, tool_name: str, result: dict[str, Any]) -> None:
    if tool_name == "nl_to_tio":
        state.tio_jsonld = result
    elif tool_name == "tmf921_create_service_intent":
        state.service_intent = result
    elif tool_name == "tmf638_resolve_inventory":
        state.inventory = result
    elif tool_name == "tmf657_build_quality_objective":
        state.quality_objective = result
    elif tool_name == "tmf653_build_service_test":
        state.service_test = result
    elif tool_name == "tmf921_delegate_resource_intent":
        state.resource_intent = result
    elif tool_name == "render_netconfig":
        state.netconfigs = {str(name): str(config) for name, config in result.items()}
