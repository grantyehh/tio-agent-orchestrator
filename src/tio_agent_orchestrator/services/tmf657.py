from __future__ import annotations

from typing import Any

from .tio_expression import extract_quality_objective


def build_quality_objective(request: dict[str, Any]) -> dict[str, Any]:
    tio_jsonld = _require_dict(request, "tio_jsonld")
    objective = extract_quality_objective(tio_jsonld)
    return {
        "@type": "ServiceQualityObjective",
        **objective,
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value
