import unittest

from tio_agent_orchestrator.tools import DEFAULT_TOOLS
from tio_agent_orchestrator.orchestrator import run_agentic_flow


class AgenticFlowTests(unittest.TestCase):
    def test_local_backend_runs_tio_jsonld_without_mock_objective_contract(self) -> None:
        tio = {
            "@context": "https://tmforum.org/schemas/intent-ontology/v1.jsonld",
            "@type": "Intent",
            "id": "intent-tc001",
            "name": "Enterprise VPN Hub-Spoke SLA Intent",
            "tenant": {"id": "tenant:星河銀行", "name": "星河銀行"},
            "intentExpectation": [
                {
                    "@type": "PropertyExpectation",
                    "expectationObject": {
                        "id": "svc:星河銀行-enterprise-vpn",
                        "name": "星河銀行 Enterprise VPN Service",
                        "@type": "Service",
                    },
                    "expectationTarget": [
                        {
                            "targetProperty": "evsla:latency",
                            "matchCondition": "LESS_THAN",
                            "targetValue": {"value": 30, "unit": "ms", "@type": "quan:Quantity"},
                            "evsla:hasStatistic": "evsla:p95",
                            "evsla:hasMeasurementMethod": "evsla:twamp",
                        }
                    ],
                }
            ],
        }

        result = run_agentic_flow(tio_jsonld=tio, max_steps=10)

        self.assertEqual(result.status, "generated")
        self.assertIn("remark latency-p95 lt 30ms", result.netconfigs["PE1"])
        self.assertEqual(DEFAULT_TOOLS["tmf657_build_quality_objective"].__module__, "tio_agent_orchestrator.services.tmf657")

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
