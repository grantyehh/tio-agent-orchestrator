from __future__ import annotations

import re
from typing import Any


def create_tio_intent(request: dict[str, Any]) -> dict[str, Any]:
    nl = _require_string(request, "nl")
    objective = _extract_objective(nl)
    return {
        "@context": {"tio": "https://example.com/tio#"},
        "@type": "tio:Intent",
        "id": "intent-demo-001",
        "description": nl,
        "target": "enterprise-vpn",
        "tenant": "星河銀行",
        "objective": objective,
    }


def _require_string(payload: dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} is required.")
    return value


def _extract_objective(nl: str) -> dict[str, Any]:
    statistic = _extract_statistic(nl)
    operator = _extract_operator(nl)
    threshold, unit = _extract_threshold(nl)
    return {
        "metric": "latency",
        "statistic": statistic,
        "operator": operator,
        "threshold": threshold,
        "unit": unit,
    }


def _extract_statistic(nl: str) -> str:
    match = re.search(r"\bp(\d{1,2})\b", nl, flags=re.IGNORECASE)
    if match:
        return f"p{match.group(1)}"
    return "p95"


def _extract_operator(nl: str) -> str:
    if re.search(r"(小於等於|不高於|<=|≤)", nl):
        return "lte"
    if re.search(r"(大於等於|不低於|>=|≥)", nl):
        return "gte"
    if re.search(r"(大於|超過|>|高於)", nl):
        return "gt"
    return "lt"


def _extract_threshold(nl: str) -> tuple[int, str]:
    match = re.search(r"(\d+)\s*(ms|毫秒)", nl, flags=re.IGNORECASE)
    if not match:
        return 50, "ms"
    unit = "ms" if match.group(2).lower() == "ms" else "ms"
    return int(match.group(1)), unit
