from __future__ import annotations

from typing import Any, Callable

from ..services import nl_to_tio, resource_renderer, tmf653, tmf657, tmf638, tmf921


ToolResult = dict[str, Any]
Tool = Callable[[dict[str, Any]], ToolResult]


DEFAULT_TOOLS: dict[str, Tool] = {
    "nl_to_tio": nl_to_tio.create_tio_intent,
    "tmf921_create_service_intent": tmf921.create_service_intent,
    "tmf638_resolve_inventory": tmf638.resolve_service_inventory,
    "tmf657_build_quality_objective": tmf657.build_quality_objective,
    "tmf653_build_service_test": tmf653.build_service_test,
    "tmf921_delegate_resource_intent": tmf921.delegate_resource_intent,
    "render_netconfig": resource_renderer.render_netconfig,
}
