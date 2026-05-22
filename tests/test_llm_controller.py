import unittest

from tio_agent_orchestrator.agent import LLMExecutionController
from tio_agent_orchestrator.llm import ScriptedDecisionProvider
from tio_agent_orchestrator.orchestrator import run_agentic_flow


class LLMControllerTests(unittest.TestCase):
    def test_llm_controller_uses_model_selected_tool_sequence(self) -> None:
        provider = ScriptedDecisionProvider(
            [
                {"tool_name": "nl_to_tio", "reason": "Need structured TIO before TMF921."},
                {"tool_name": "tmf921_create_service_intent", "reason": "Register service intent."},
                {"tool_name": "tmf638_resolve_inventory", "reason": "Resolve active service."},
                {"tool_name": "tmf657_build_quality_objective", "reason": "Build SLA objective."},
                {"tool_name": "tmf653_build_service_test", "reason": "Prepare service test."},
                {"tool_name": "tmf921_delegate_resource_intent", "reason": "Delegate to resource domain."},
                {"tool_name": "render_netconfig", "reason": "Render candidate config."},
            ]
        )

        result = run_agentic_flow(
            nl="確保星河銀行總部到所有分點延遲 p95 小於 50ms",
            controller=LLMExecutionController(provider),
            max_steps=10,
        )

        self.assertEqual(result.status, "generated")
        self.assertEqual(provider.calls, 7)
        self.assertEqual(result.trace[0].reason, "Need structured TIO before TMF921.")
        self.assertEqual(result.trace[-1].controller, "llm")
        self.assertIn("policy-map SLA-GUARD", result.netconfigs["PE1"])

    def test_llm_controller_rejects_unavailable_tools(self) -> None:
        provider = ScriptedDecisionProvider(
            [{"tool_name": "push_to_router", "reason": "Try to configure live network."}]
        )

        result = run_agentic_flow(
            nl="確保星河銀行總部到所有分點延遲 p95 小於 50ms",
            controller=LLMExecutionController(provider),
            max_steps=3,
        )

        self.assertEqual(result.status, "rejected")
        self.assertEqual(result.trace, [])
        self.assertIn("LLM selected unavailable tool: push_to_router", result.errors)


if __name__ == "__main__":
    unittest.main()

