from __future__ import annotations

from typing import Any


def build_quality_objective(request: dict[str, Any]) -> dict[str, Any]:
    tio_jsonld = _require_dict(request, "tio_jsonld")
    objective = _require_dict(tio_jsonld, "objective")
    return {
        "@type": "ServiceQualityObjective",
        "metric": objective.get("metric", "latency"),
        "statistic": objective.get("statistic", "p95"),
        "threshold": {
            "operator": objective.get("operator", "lt"),
            "value": objective.get("threshold", 50),
            "unit": objective.get("unit", "ms"),
        },
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value

