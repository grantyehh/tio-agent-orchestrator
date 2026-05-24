from __future__ import annotations

import re
from typing import Any


_OPERATORS = {
    "LESS_THAN": "lt",
    "LESS_THAN_OR_EQUAL": "lte",
    "GREATER_THAN": "gt",
    "GREATER_THAN_OR_EQUAL": "gte",
    "EQUALS": "eq",
}


def extract_quality_objective(tio_jsonld: dict[str, Any]) -> dict[str, Any]:
    objective = tio_jsonld.get("objective")
    if isinstance(objective, dict):
        return {
            "metric": _normalize_term(str(objective.get("metric", "latency"))),
            "statistic": _normalize_term(str(objective.get("statistic", "p95"))),
            "threshold": {
                "operator": str(objective.get("operator", "lt")),
                "value": objective.get("threshold", 50),
                "unit": str(objective.get("unit", "ms")),
            },
            "measurementMethod": str(objective.get("measurementMethod", "twamp")),
        }

    target = _first_expectation_target(tio_jsonld)
    target_value = target.get("evsla:hasThreshold") or target.get("targetValue") or {}
    if not isinstance(target_value, dict):
        target_value = {"value": target_value}

    metric = target.get("evsla:hasMetric") or target.get("targetProperty") or "latency"
    statistic = target.get("evsla:hasStatistic") or "p95"
    method = target.get("evsla:hasMeasurementMethod") or "twamp"

    return {
        "metric": _normalize_term(str(metric)),
        "statistic": _normalize_term(str(statistic)),
        "threshold": {
            "operator": _normalize_operator(str(target.get("matchCondition", "LESS_THAN"))),
            "value": target_value.get("value", target_value),
            "unit": str(target_value.get("unit", "")),
        },
        "measurementMethod": _normalize_term(str(method)),
    }


def extract_requirement_summaries(tio_jsonld: dict[str, Any]) -> list[dict[str, Any]]:
    objective = tio_jsonld.get("objective")
    if isinstance(objective, dict):
        quality = extract_quality_objective(tio_jsonld)
        return [_summary_from_quality(quality)]

    summaries: list[dict[str, Any]] = []
    for expectation in tio_jsonld.get("intentExpectation", []):
        if not isinstance(expectation, dict):
            continue
        for target in expectation.get("expectationTarget", []):
            if not isinstance(target, dict):
                continue
            target_value = target.get("evsla:hasThreshold") or target.get("targetValue") or {}
            if not isinstance(target_value, dict):
                target_value = {"value": target_value}
            summaries.append(
                {
                    "metric": _normalize_term(str(target.get("evsla:hasMetric") or target.get("targetProperty") or "")),
                    "statistic": _normalize_term(str(target.get("evsla:hasStatistic") or "")),
                    "operator": _normalize_operator(str(target.get("matchCondition", ""))),
                    "value": target_value.get("value", target_value),
                    "unit": str(target_value.get("unit", "")),
                    "scope": _normalize_term(str(target.get("evsla:hasScope") or "")),
                    "measurementMethod": _normalize_term(str(target.get("evsla:hasMeasurementMethod") or "")),
                    "timeWindow": _normalize_term(str(target.get("evsla:hasTimeWindow") or "")),
                    "sourcePath": "intentExpectation[].expectationTarget[]",
                }
            )
    return summaries


def _first_expectation_target(tio_jsonld: dict[str, Any]) -> dict[str, Any]:
    for expectation in tio_jsonld.get("intentExpectation", []):
        if not isinstance(expectation, dict):
            continue
        for target in expectation.get("expectationTarget", []):
            if isinstance(target, dict):
                return target
    raise ValueError("TIO JSON-LD must include objective or intentExpectation[].expectationTarget[].")


def _normalize_operator(value: str) -> str:
    return _OPERATORS.get(value, value.lower())


def _normalize_term(value: str) -> str:
    if not value:
        return ""
    term = value.rsplit(":", 1)[-1]
    term = re.sub(r"(?<!^)(?=[A-Z])", "_", term).lower()
    return term.replace("-", "_")


def _summary_from_quality(quality: dict[str, Any]) -> dict[str, Any]:
    threshold = quality.get("threshold", {})
    if not isinstance(threshold, dict):
        threshold = {}
    return {
        "metric": quality.get("metric", ""),
        "statistic": quality.get("statistic", ""),
        "operator": threshold.get("operator", ""),
        "value": threshold.get("value"),
        "unit": threshold.get("unit", ""),
        "scope": "",
        "measurementMethod": quality.get("measurementMethod", ""),
        "timeWindow": "",
        "sourcePath": "objective",
    }
