from __future__ import annotations

from typing import Any


def create_service_intent(request: dict[str, Any]) -> dict[str, Any]:
    tio_jsonld = _require_dict(request, "tio_jsonld")
    intent_id = str(tio_jsonld.get("id", "intent-demo-001"))
    return {
        "@type": "Intent",
        "id": f"tmf921-service-{intent_id}",
        "intentSpecification": {"@type": "TIOJsonLdIntent"},
        "expression": tio_jsonld,
        "lifecycleStatus": "acknowledged",
    }


def delegate_resource_intent(request: dict[str, Any]) -> dict[str, Any]:
    service_intent = _require_dict(request, "service_intent")
    inventory = _require_dict(request, "inventory")
    quality_objective = _require_dict(request, "quality_objective")
    service_test = _require_dict(request, "service_test")
    return {
        "@type": "Intent",
        "id": f"{service_intent.get('id', 'tmf921-service-intent')}-resource",
        "domain": "transport-resource-domain",
        "expression": {
            "objective": quality_objective,
            "inventory": inventory,
            "test": service_test,
        },
        "lifecycleStatus": "delegated",
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value

