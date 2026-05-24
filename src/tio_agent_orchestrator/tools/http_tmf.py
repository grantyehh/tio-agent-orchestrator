from __future__ import annotations

import json
import urllib.request
from typing import Any

from .local_tmf import Tool


ENDPOINTS = {
    "nl_to_tio": "/nl-to-tio",
    "tmf921_create_service_intent": "/tmf921/service-intents",
    "tmf638_resolve_inventory": "/tmf638/service-inventory/resolve",
    "tmf657_build_quality_objective": "/tmf657/service-quality/objectives",
    "tmf653_build_service_test": "/tmf653/service-tests",
    "tmf921_delegate_resource_intent": "/tmf921/resource-intents",
    "render_netconfig": "/resource-domain/netconfig/render",
}


def build_http_tools(base_url: str) -> dict[str, Tool]:
    return {
        tool_name: _make_http_tool(base_url.rstrip("/"), endpoint)
        for tool_name, endpoint in ENDPOINTS.items()
    }


def _make_http_tool(base_url: str, endpoint: str) -> Tool:
    def call(request: dict[str, Any]) -> dict[str, Any]:
        return _post_json(f"{base_url}{endpoint}", request)

    return call


def _post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.loads(response.read().decode("utf-8"))
    if not isinstance(body, dict):
        raise RuntimeError(f"Expected JSON object from {url}.")
    return body
