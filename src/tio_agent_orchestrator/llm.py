from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Protocol


class DecisionProvider(Protocol):
    def choose_action(self, prompt: dict[str, Any]) -> dict[str, str]:
        """Return a constrained action: {"tool_name": "...", "reason": "..."}."""


@dataclass
class ScriptedDecisionProvider:
    decisions: list[dict[str, str]]
    calls: int = 0

    def choose_action(self, prompt: dict[str, Any]) -> dict[str, str]:
        if self.calls >= len(self.decisions):
            raise RuntimeError("ScriptedDecisionProvider has no remaining decisions.")
        decision = self.decisions[self.calls]
        self.calls += 1
        return decision


class OpenAIResponsesDecisionProvider:
    """OpenAI Responses API provider using only the Python standard library."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str = "https://api.openai.com/v1/responses",
        timeout_seconds: int = 60,
    ) -> None:
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-5-mini")
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for --controller llm.")

    def choose_action(self, prompt: dict[str, Any]) -> dict[str, str]:
        payload = {
            "model": self.model,
            "instructions": (
                "You are the execution brain for an NL/TIO to network-config orchestrator. "
                "Choose exactly one next tool from available_tools. Do not invent tools. "
                "Return only the JSON object required by the schema."
            ),
            "input": json.dumps(prompt, ensure_ascii=False),
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "next_tmf_action",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "tool_name": {"type": "string"},
                            "reason": {"type": "string"},
                        },
                        "required": ["tool_name", "reason"],
                    },
                }
            },
        }
        request = urllib.request.Request(
            self.base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"OpenAI Responses API error {exc.code}: {detail}") from exc
        return _extract_structured_output(body)


def _extract_structured_output(body: dict[str, Any]) -> dict[str, str]:
    if isinstance(body.get("output_text"), str):
        return _parse_decision_text(body["output_text"])

    for item in body.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if content.get("type") == "output_text" and isinstance(content.get("text"), str):
                return _parse_decision_text(content["text"])

    raise RuntimeError("OpenAI response did not contain structured output text.")


def _parse_decision_text(text: str) -> dict[str, str]:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise RuntimeError("LLM decision must be a JSON object.")
    tool_name = data.get("tool_name")
    reason = data.get("reason")
    if not isinstance(tool_name, str) or not isinstance(reason, str):
        raise RuntimeError("LLM decision requires string tool_name and reason.")
    return {"tool_name": tool_name, "reason": reason}
