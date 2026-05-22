from __future__ import annotations

from typing import Any


def render_netconfig(request: dict[str, Any]) -> dict[str, Any]:
    resource_intent = _require_dict(request, "resource_intent")
    expression = _require_dict(resource_intent, "expression")
    objective = _require_dict(expression, "objective")
    threshold = _require_dict(objective, "threshold")
    operator = threshold.get("operator", "lt")
    value = threshold.get("value", 50)
    unit = threshold.get("unit", "ms")
    config = "\n".join(
        [
            "policy-map SLA-GUARD",
            " class REALTIME",
            "  set dscp ef",
            f"  remark latency-p95 {operator} {value}{unit}",
            "!",
            "ip sla 100",
            " udp-jitter 10.0.0.1 5000",
            " frequency 30",
            "!",
        ]
    )
    return {"PE1": config, "PE2": config.replace("10.0.0.1", "10.0.0.2")}


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value

