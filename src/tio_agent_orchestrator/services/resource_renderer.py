from __future__ import annotations

from typing import Any


def render_netconfig(request: dict[str, Any]) -> dict[str, Any]:
    resource_intent = _require_dict(request, "resource_intent")
    expression = _require_dict(resource_intent, "expression")
    objective = _require_dict(expression, "objective")
    inventory = _require_dict(expression, "inventory")
    service_test = _require_dict(expression, "test")
    threshold = _require_dict(objective, "threshold")
    attachment_points = _attachment_points(inventory)
    probe_profile = service_test.get("probeProfile", {})
    if not isinstance(probe_profile, dict):
        probe_profile = {}
    operator = threshold.get("operator", "lt")
    value = threshold.get("value", 50)
    unit = threshold.get("unit", "ms")
    metric = objective.get("metric", "latency")
    statistic = objective.get("statistic", "p95")
    frequency = probe_profile.get("frequencySeconds", 30)
    base_ip = str(probe_profile.get("targetBaseIp", "10.0.0.1"))
    test_measure = str(service_test.get("testMeasure", "twamp-latency"))
    return {
        node: _render_node_config(
            node=node,
            sla_id=100 + index,
            target_ip=_offset_ip(base_ip, index),
            test_measure=test_measure,
            metric=str(metric),
            statistic=str(statistic),
            operator=str(operator),
            value=value,
            unit=str(unit),
            frequency=frequency,
        )
        for index, node in enumerate(attachment_points)
    }


def _require_dict(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value


def _attachment_points(inventory: dict[str, Any]) -> list[str]:
    for characteristic in inventory.get("serviceCharacteristic", []):
        if characteristic.get("name") != "attachmentPoints":
            continue
        value = characteristic.get("value")
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return value
    raise ValueError("inventory.serviceCharacteristic attachmentPoints is required.")


def _render_node_config(
    *,
    node: str,
    sla_id: int,
    target_ip: str,
    test_measure: str,
    metric: str,
    statistic: str,
    operator: str,
    value: Any,
    unit: str,
    frequency: Any,
) -> str:
    operation = "udp-jitter" if test_measure == "twamp-latency" else "icmp-echo"
    lines = [
        f"! source-node {node}",
        "policy-map SLA-GUARD",
        " class REALTIME",
        "  set dscp ef",
        f"  remark {metric}-{statistic} {operator} {value}{unit}",
        "!",
        f"ip sla {sla_id}",
        f" {operation} {target_ip} 5000" if operation == "udp-jitter" else f" {operation} {target_ip}",
        f" frequency {frequency}",
        "!",
    ]
    return "\n".join(lines)


def _offset_ip(base_ip: str, offset: int) -> str:
    parts = base_ip.split(".")
    if len(parts) != 4:
        return base_ip
    try:
        last_octet = int(parts[-1]) + offset
    except ValueError:
        return base_ip
    return ".".join([*parts[:-1], str(last_octet)])
