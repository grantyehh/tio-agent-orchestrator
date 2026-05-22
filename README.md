# TIO Agent Orchestrator

Agentic execution controller for NL/TIO to TMF-guided network configuration.

This repo is intentionally separate from `tio-to-network-mvp`. The existing MVP
is a deterministic baseline pipeline. This project explores an execution
controller that observes intermediate TMF results, chooses the next tool call,
records a trace, and finalizes or rejects the intent.

## Architecture

```text
NL or TIO JSON-LD
  -> Controller decides next action
  -> local tool call or TMF HTTP service call
  -> Tool result updates AgentState
  -> repeat until render_netconfig or reject_intent
```

The default `--controller llm` path uses an OpenAI-backed controller that only
chooses the next allowed tool. It does not generate TMF payloads. Tool requests
are built from `AgentState`, and tool responses become the trace and the next
state observation.

Available controllers:

- `llm`: OpenAI Responses API controller. Requires `OPENAI_API_KEY`.
- `scripted`: local scripted decision provider that uses the same LLM controller
  path for smoke testing without an API key.
- `rule`: deterministic fallback controller.

Available tool backends:

- `local`: in-process fallback tools from `tools/mock_tmf.py`.
- `http`: TMF HTTP server backed by service modules under `services/`.

The tool sequence is:

- `nl_to_tio`
- `tmf921_create_service_intent`
- `tmf638_resolve_inventory`
- `tmf657_build_quality_objective`
- `tmf653_build_service_test`
- `tmf921_delegate_resource_intent`
- `render_netconfig`

With the HTTP backend, the service modules own the payload generation:

- `services/nl_to_tio.py`: extracts the TIO objective from NL, including latency
  threshold such as `30ms` or `50ms`.
- `services/tmf921.py`: creates service intent and resource intent payloads.
- `services/tmf638.py`: resolves service inventory and attachment points.
- `services/tmf657.py`: builds quality objective payloads from TIO.
- `services/tmf653.py`: builds test context and probe profile.
- `services/resource_renderer.py`: renders per-node config from TMF921 resource
  intent, TMF638 attachment points, TMF657 threshold, and TMF653 probe profile.

## Setup

Install the package in editable mode so console scripts and dependencies such as
`python-dotenv` are available:

```bash
python3 -m pip install -e .
```

## Run With The LLM Agent

Set an OpenAI API key in `.env`, then run the LLM controller. The CLI loads
`.env` with `python-dotenv`.

```bash
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-5-mini
```

The LLM decides each next TMF-style tool call from the current state and the
available action list.

```bash
PYTHONPATH=src python3 -m tio_agent_orchestrator.cli \
  --controller llm \
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 30ms" \
  --out-dir out/llm-demo
```

Use `--model` or `OPENAI_MODEL` to override the default model.

## Local Smoke Run

```bash
PYTHONPATH=src python3 -m tio_agent_orchestrator.cli \
  --controller scripted \
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 30ms" \
  --out-dir out/demo
```

`--controller scripted` uses the same LLM-controller path with a local scripted
decision provider, so it verifies the agent loop without requiring an API key.
`--controller rule` runs the deterministic fallback.

## TMF HTTP Server Backend

Run the TMF service-module API as a local process:

```bash
PYTHONPATH=src python3 -m tio_agent_orchestrator.tmf_server \
  --host 127.0.0.1 \
  --port 18080
```

If installed as a package, the same server is available as `tio-tmf-server`.

Or run it in a container:

```bash
docker compose up --build tmf-server
```

Then run the agent against the HTTP backend:

```bash
PYTHONPATH=src python3 -m tio_agent_orchestrator.cli \
  --controller llm \
  --tool-backend http \
  --tmf-base-url http://127.0.0.1:18080 \
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 30ms" \
  --out-dir out/http-llm-demo
```

In this mode, the LLM only chooses the next tool. TMF-shaped payloads come from
the HTTP service-module response and are recorded in `trace.json`. The final
config is payload-driven. For example, `p95 小於 30ms` flows through
NL-to-TIO, TMF657, TMF921 resource intent, and renders:

```text
remark latency-p95 lt 30ms
```

Artifacts:

```text
out/demo/
  trace.json
  result.json
  netconfig/
    PE1.cfg
    PE2.cfg
```

## Test

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
