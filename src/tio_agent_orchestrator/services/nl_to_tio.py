from __future__ import annotations

from typing import Any


def create_tio_intent(request: dict[str, Any]) -> dict[str, Any]:
    nl = _require_string(request, "nl")
    return {
        "@context": {"tio": "https://example.com/tio#"},
        "@type": "tio:Intent",
        "id": "intent-demo-001",
        "description": nl,
        "target": "enterprise-vpn",
        "tenant": "星河銀行",
        "objective": {
            "metric": "latency",
            "statistic": "p95",
            "operator": "lt",
            "threshold": 50,
            "unit": "ms",
        },
    }


def _require_string(payload: dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} is required.")
    return value

