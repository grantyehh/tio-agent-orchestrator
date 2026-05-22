import unittest

from tio_agent_orchestrator.orchestrator import run_agentic_flow


class AgenticFlowTests(unittest.TestCase):
    def test_agentic_flow_calls_tmf_tools_and_finalizes_netconfig(self) -> None:
        result = run_agentic_flow(
            nl="確保星河銀行總部到所有分點延遲 p95 小於 50ms",
            max_steps=10,
        )

        self.assertEqual(result.status, "generated")
        self.assertTrue(result.netconfigs)
        self.assertIn("PE1", result.netconfigs)
        self.assertIn("policy-map SLA-GUARD", result.netconfigs["PE1"])
        self.assertEqual(
            [step.tool_name for step in result.trace],
            [
                "nl_to_tio",
                "tmf921_create_service_intent",
                "tmf638_resolve_inventory",
                "tmf657_build_quality_objective",
                "tmf653_build_service_test",
                "tmf921_delegate_resource_intent",
                "render_netconfig",
            ],
        )


if __name__ == "__main__":
    unittest.main()

