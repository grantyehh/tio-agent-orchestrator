from __future__ import annotations

import hashlib
from typing import Any

from .services.tio_expression import extract_requirement_summaries
from .state import AgentRunResult


USED_FIELDS = [
    "metric",
    "statistic",
    "operator",
    "threshold.value",
    "threshold.unit",
    "inventory.serviceCharacteristic[attachmentPoints]",
    "serviceTest.testMeasure",
    "serviceTest.probeProfile.targetBaseIp",
    "serviceTest.probeProfile.frequencySeconds",
]


def build_operational_summary(result: AgentRunResult) -> dict[str, Any]:
    tio_jsonld = result.tio_jsonld or {}
    return {
        "caseId": tio_jsonld.get("id"),
        "status": result.status,
        "requirements": extract_requirement_summaries(tio_jsonld) if tio_jsonld else [],
        "usedFields": USED_FIELDS,
        "configHashes": {
            node: hashlib.sha256(config.encode("utf-8")).hexdigest()
            for node, config in sorted(result.netconfigs.items())
        },
        "generatedNodes": sorted(result.netconfigs),
        "ignoredTioFieldGroups": [
            "description",
            "intentOwner",
            "intentReport",
            "expectationObject",
            "intentContext details beyond fields mapped by services",
        ],
    }
