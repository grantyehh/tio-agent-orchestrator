from __future__ import annotations

import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from .agent import ExecutionController, LLMExecutionController
from .llm import OpenAIResponsesDecisionProvider, ScriptedDecisionProvider
from .orchestrator import run_agentic_flow
from .summary import build_operational_summary
from .tools import build_http_tools


def main(argv: list[str] | None = None) -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Run the TIO agentic orchestrator.")
    parser.add_argument("--nl", help="Natural-language intent.")
    parser.add_argument("--jsonld", type=Path, help="Existing TIO JSON-LD file.")
    parser.add_argument("--out-dir", type=Path, default=Path("out/agent-demo"))
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument(
        "--controller",
        choices=["llm", "scripted", "rule"],
        default="llm",
        help="Use a real OpenAI LLM brain, a local scripted LLM-brain smoke test, or deterministic fallback.",
    )
    parser.add_argument("--model", help="OpenAI model for --controller llm. Defaults to OPENAI_MODEL or gpt-5-mini.")
    parser.add_argument(
        "--tool-backend",
        choices=["local", "http"],
        default="local",
        help="Run tools in-process or call TMF HTTP servers.",
    )
    parser.add_argument("--tmf-base-url", default="http://127.0.0.1:18080", help="Base URL for --tool-backend http.")
    args = parser.parse_args(argv)

    if bool(args.nl) == bool(args.jsonld):
        parser.error("Provide exactly one of --nl or --jsonld.")

    payload = None
    if args.jsonld:
        payload = json.loads(args.jsonld.read_text(encoding="utf-8"))

    result = run_agentic_flow(
        nl=args.nl,
        tio_jsonld=payload,
        max_steps=args.max_steps,
        controller=_build_controller(args.controller, args.model),
        tools=build_http_tools(args.tmf_base_url) if args.tool_backend == "http" else None,
    )
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "trace.json").write_text(
        json.dumps([step.__dict__ for step in result.trace], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (args.out_dir / "result.json").write_text(
        json.dumps(
            {
                "status": result.status,
                "errors": result.errors,
                "tioJsonLd": result.tio_jsonld,
                "serviceIntent": result.service_intent,
                "inventory": result.inventory,
                "qualityObjective": result.quality_objective,
                "serviceTest": result.service_test,
                "resourceIntent": result.resource_intent,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.out_dir / "summary.json").write_text(
        json.dumps(build_operational_summary(result), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    config_dir = args.out_dir / "netconfig"
    config_dir.mkdir(exist_ok=True)
    for node, config in result.netconfigs.items():
        (config_dir / f"{node}.cfg").write_text(config, encoding="utf-8")

    print(args.out_dir)
    return 0 if result.status == "generated" else 1


def _build_controller(name: str, model: str | None) -> ExecutionController | LLMExecutionController:
    if name == "rule":
        return ExecutionController()
    if name == "scripted":
        return LLMExecutionController(
            ScriptedDecisionProvider(
                [
                    {"tool_name": "nl_to_tio", "reason": "Convert NL to structured TIO."},
                    {"tool_name": "tmf921_create_service_intent", "reason": "Create service-layer intent."},
                    {"tool_name": "tmf638_resolve_inventory", "reason": "Resolve service inventory."},
                    {"tool_name": "tmf657_build_quality_objective", "reason": "Build quality objective."},
                    {"tool_name": "tmf653_build_service_test", "reason": "Build service test context."},
                    {"tool_name": "tmf921_delegate_resource_intent", "reason": "Delegate resource intent."},
                    {"tool_name": "render_netconfig", "reason": "Render candidate network config."},
                ]
            )
        )
    return LLMExecutionController(OpenAIResponsesDecisionProvider(model=model))


if __name__ == "__main__":
    raise SystemExit(main())
