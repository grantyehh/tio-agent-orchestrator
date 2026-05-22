# TIO Agent Orchestrator

Agentic execution controller for NL/TIO to TMF-guided network configuration.

This repo is intentionally separate from `tio-to-network-mvp`. The existing MVP
is a deterministic baseline pipeline. This project explores an execution
controller that observes intermediate TMF results, chooses the next tool call,
records a trace, and finalizes or rejects the intent.

## Architecture

```text
NL or TIO JSON-LD
  -> ExecutionController decides next action
  -> TMF-style tool call
  -> Tool result updates AgentState
  -> repeat until render_netconfig or reject_intent
```

The first implementation uses local mock tools with MCP-style boundaries:

- `nl_to_tio`
- `tmf921_create_service_intent`
- `tmf638_resolve_inventory`
- `tmf657_build_quality_objective`
- `tmf653_build_service_test`
- `tmf921_delegate_resource_intent`
- `render_netconfig`

The `ExecutionController` is rule-based for now. The class boundary is where an
LLM planner can be introduced later without changing the tool contracts or
state trace format.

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
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 50ms" \
  --out-dir out/llm-demo
```

Use `--model` or `OPENAI_MODEL` to override the default model.

## Local Smoke Run

```bash
PYTHONPATH=src python3 -m tio_agent_orchestrator.cli \
  --controller scripted \
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 50ms" \
  --out-dir out/demo
```

`--controller scripted` uses the same LLM-controller path with a local scripted
decision provider, so it verifies the agent loop without requiring an API key.
`--controller rule` runs the deterministic fallback.

## TMF HTTP Server Backend

Run the TMF-shaped mock API as a local process:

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
  --nl "確保星河銀行總部到所有分點延遲 p95 小於 50ms" \
  --out-dir out/http-llm-demo
```

In this mode, the LLM only chooses the next tool. TMF-shaped payloads come from
the HTTP server response and are recorded in `trace.json`.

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
