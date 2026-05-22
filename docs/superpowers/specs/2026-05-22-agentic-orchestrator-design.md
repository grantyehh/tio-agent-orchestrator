# Agentic Orchestrator Design

## Goal

Build a separate repo for an agentic execution controller that can drive
NL/TIO-to-netconfig realization by calling TMF-style tools and deciding the next
step from intermediate results.

## Boundary

The existing `tio-to-network-mvp` repo remains the deterministic baseline. This
repo owns the agent loop, state model, trace, and tool boundary. TMF behavior is
mocked locally first, but every tool uses a request/result shape that can later
be replaced by CLI calls, HTTP servers, or MCP tools.

## First Version

The first controller is rule-based, not provider-backed LLM. This keeps the
execution behavior testable while preserving a clean insertion point for an LLM
planner. The controller may only call registered tools and stops on either
`generated`, `rejected`, or `max_steps`.

