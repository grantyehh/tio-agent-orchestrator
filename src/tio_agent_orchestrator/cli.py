from __future__ import annotations

import argparse
import json
from pathlib import Path

from .orchestrator import run_agentic_flow


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the TIO agentic orchestrator.")
    parser.add_argument("--nl", help="Natural-language intent.")
    parser.add_argument("--jsonld", type=Path, help="Existing TIO JSON-LD file.")
    parser.add_argument("--out-dir", type=Path, default=Path("out/agent-demo"))
    parser.add_argument("--max-steps", type=int, default=12)
    args = parser.parse_args(argv)

    if bool(args.nl) == bool(args.jsonld):
        parser.error("Provide exactly one of --nl or --jsonld.")

    payload = None
    if args.jsonld:
        payload = json.loads(args.jsonld.read_text(encoding="utf-8"))

    result = run_agentic_flow(nl=args.nl, tio_jsonld=payload, max_steps=args.max_steps)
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
    config_dir = args.out_dir / "netconfig"
    config_dir.mkdir(exist_ok=True)
    for node, config in result.netconfigs.items():
        (config_dir / f"{node}.cfg").write_text(config, encoding="utf-8")

    print(args.out_dir)
    return 0 if result.status == "generated" else 1


if __name__ == "__main__":
    raise SystemExit(main())

