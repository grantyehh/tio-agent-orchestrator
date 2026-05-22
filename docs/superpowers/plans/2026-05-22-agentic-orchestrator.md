# Agentic Orchestrator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Scaffold a separate agentic orchestrator repo that can run NL/TIO through TMF-style tools and produce netconfig with a trace.

**Architecture:** Keep the execution controller, state model, and tools separate. Use local mock tools first, with MCP-style request/result boundaries for later replacement.

**Tech Stack:** Python 3.11+, standard library `unittest`, setuptools package layout.

---

### Task 1: Core Agent Loop

**Files:**
- Create: `src/tio_agent_orchestrator/state.py`
- Create: `src/tio_agent_orchestrator/agent.py`
- Create: `src/tio_agent_orchestrator/orchestrator.py`
- Test: `tests/test_orchestrator.py`

- [x] Write a failing unittest for NL input producing a trace and netconfig.
- [x] Verify the test fails because the package does not exist.
- [x] Implement minimal state, controller, and orchestration loop.
- [x] Run unittest and verify it passes.

### Task 2: TMF-Style Tools

**Files:**
- Create: `src/tio_agent_orchestrator/tools/mock_tmf.py`

- [x] Add local tool callables for NL-to-TIO, TMF921, TMF638, TMF657, TMF653, delegation, and config rendering.
- [x] Keep each tool request/result serializable for future MCP or CLI transport.

### Task 3: CLI and Docs

**Files:**
- Create: `src/tio_agent_orchestrator/cli.py`
- Create: `README.md`
- Create: `pyproject.toml`

- [x] Add CLI entrypoint that writes trace, result, and per-node config artifacts.
- [x] Document architecture, run command, and test command.

