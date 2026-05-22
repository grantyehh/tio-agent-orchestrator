from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


ToolResult = dict[str, Any]
Tool = Callable[[dict[str, Any]], ToolResult]


def nl_to_tio(request: dict[str, Any]) -> ToolResult:
    nl = request["nl"]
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


def tmf921_create_service_intent(request: dict[str, Any]) -> ToolResult:
    tio = request["tio_jsonld"]
    return {
        "@type": "Intent",
        "id": "tmf921-service-intent-demo-001",
        "intentSpecification": {"@type": "TIOJsonLdIntent"},
        "expression": tio,
        "lifecycleStatus": "acknowledged",
    }


def tmf638_resolve_inventory(request: dict[str, Any]) -> ToolResult:
    return {
        "@type": "Service",
        "id": "svc-enterprise-vpn-demo",
        "name": "Enterprise VPN Hub-Spoke SLA",
        "serviceType": "enterprise-vpn",
        "state": "active",
        "serviceCharacteristic": [
            {"name": "hubSite", "value": "HQ"},
            {"name": "spokeSites", "value": ["BR1", "BR2"]},
            {"name": "attachmentPoints", "value": ["PE1", "PE2"]},
        ],
    }


def tmf657_build_quality_objective(request: dict[str, Any]) -> ToolResult:
    objective = request["tio_jsonld"]["objective"]
    return {
        "@type": "ServiceQualityObjective",
        "metric": objective["metric"],
        "statistic": objective["statistic"],
        "threshold": {
            "operator": objective["operator"],
            "value": objective["threshold"],
            "unit": objective["unit"],
        },
    }


def tmf653_build_service_test(request: dict[str, Any]) -> ToolResult:
    inventory = request["inventory"]
    return {
        "@type": "ServiceTest",
        "testMeasure": "twamp-latency",
        "relatedService": {"id": inventory["id"], "name": inventory["name"]},
        "mode": "pre-activation-dry-run",
    }


def tmf921_delegate_resource_intent(request: dict[str, Any]) -> ToolResult:
    return {
        "@type": "Intent",
        "id": "tmf921-resource-intent-demo-001",
        "domain": "transport-resource-domain",
        "expression": {
            "objective": request["quality_objective"],
            "inventory": request["inventory"],
            "test": request["service_test"],
        },
        "lifecycleStatus": "delegated",
    }


def render_netconfig(request: dict[str, Any]) -> ToolResult:
    objective = request["resource_intent"]["expression"]["objective"]
    threshold = objective["threshold"]
    config = "\n".join(
        [
            "policy-map SLA-GUARD",
            " class REALTIME",
            f"  set dscp ef",
            f"  remark latency-p95 {threshold['operator']} {threshold['value']}{threshold['unit']}",
            "!",
            "ip sla 100",
            " udp-jitter 10.0.0.1 5000",
            " frequency 30",
            "!",
        ]
    )
    return {"PE1": config, "PE2": config.replace("10.0.0.1", "10.0.0.2")}


DEFAULT_TOOLS: dict[str, Tool] = {
    "nl_to_tio": nl_to_tio,
    "tmf921_create_service_intent": tmf921_create_service_intent,
    "tmf638_resolve_inventory": tmf638_resolve_inventory,
    "tmf657_build_quality_objective": tmf657_build_quality_objective,
    "tmf653_build_service_test": tmf653_build_service_test,
    "tmf921_delegate_resource_intent": tmf921_delegate_resource_intent,
    "render_netconfig": render_netconfig,
}

