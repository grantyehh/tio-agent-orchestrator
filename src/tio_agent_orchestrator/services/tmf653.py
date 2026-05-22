from __future__ import annotations

from typing import Any


def build_service_test(request: dict[str, Any]) -> dict[str, Any]:
    inventory = _require_dict(request, "inventory")
    quality_objective = _require_dict(request, "quality_objective")
    return {
        "@type": "ServiceTest",
        "testMeasure": "twamp-latency",
        "relatedService": {"id": inventory.get("id"), "name": inventory.get("name")},
        "qualityObjective": quality_objective,
        "probeProfile": {"targetBaseIp": "10.0.0.1", "frequencySeconds": 30},
        "mode": "pre-activation-dry-run",
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value
