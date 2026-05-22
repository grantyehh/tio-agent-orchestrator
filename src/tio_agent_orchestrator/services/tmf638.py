from __future__ import annotations

from typing import Any


def resolve_service_inventory(request: dict[str, Any]) -> dict[str, Any]:
    service_intent = _require_dict(request, "service_intent")
    tio_jsonld = _require_dict(request, "tio_jsonld")
    target = str(tio_jsonld.get("target", "enterprise-vpn"))
    tenant = str(tio_jsonld.get("tenant", "unknown-tenant"))
    return {
        "@type": "Service",
        "id": f"svc-{target}-demo",
        "name": "Enterprise VPN Hub-Spoke SLA",
        "serviceType": target,
        "state": "active",
        "relatedParty": [{"role": "tenant", "name": tenant}],
        "serviceRelationship": [{"relationshipType": "realizes", "service": {"id": service_intent.get("id")}}],
        "serviceCharacteristic": [
            {"name": "hubSite", "value": "HQ"},
            {"name": "spokeSites", "value": ["BR1", "BR2"]},
            {"name": "attachmentPoints", "value": ["PE1", "PE2"]},
        ],
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value

