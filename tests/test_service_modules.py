import unittest

from tio_agent_orchestrator.services import nl_to_tio, resource_renderer, tmf653, tmf657, tmf638, tmf921


class ServiceModuleTests(unittest.TestCase):
    def test_quality_objective_reads_tio_intent_expectation_target(self) -> None:
        tio = {
            "@type": "Intent",
            "id": "intent-tc001",
            "intentExpectation": [
                {
                    "@type": "PropertyExpectation",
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

        quality = tmf657.build_quality_objective({"tio_jsonld": tio})

        self.assertEqual(quality["metric"], "latency")
        self.assertEqual(quality["statistic"], "p95")
        self.assertEqual(quality["threshold"], {"operator": "lt", "value": 30, "unit": "ms"})

    def test_nl_to_tio_extracts_latency_threshold_from_input(self) -> None:
        tio = nl_to_tio.create_tio_intent({"nl": "確保星河銀行總部到所有分點延遲 p95 小於 30ms"})

        self.assertEqual(tio["objective"]["statistic"], "p95")
        self.assertEqual(tio["objective"]["operator"], "lt")
        self.assertEqual(tio["objective"]["threshold"], 30)
        self.assertEqual(tio["objective"]["unit"], "ms")

    def test_tmf_service_modules_build_end_to_end_payloads(self) -> None:
        tio = nl_to_tio.create_tio_intent({"nl": "確保星河銀行總部到所有分點延遲 p95 小於 50ms"})
        service_intent = tmf921.create_service_intent({"tio_jsonld": tio})
        inventory = tmf638.resolve_service_inventory({"service_intent": service_intent, "tio_jsonld": tio})
        quality = tmf657.build_quality_objective({"tio_jsonld": tio})
        service_test = tmf653.build_service_test({"inventory": inventory, "quality_objective": quality})
        resource_intent = tmf921.delegate_resource_intent(
            {
                "service_intent": service_intent,
                "inventory": inventory,
                "quality_objective": quality,
                "service_test": service_test,
            }
        )
        netconfigs = resource_renderer.render_netconfig({"resource_intent": resource_intent})

        self.assertEqual(service_intent["lifecycleStatus"], "acknowledged")
        self.assertEqual(inventory["serviceType"], "enterprise-vpn")
        self.assertEqual(quality["threshold"]["value"], 50)
        self.assertEqual(service_test["relatedService"]["id"], inventory["id"])
        self.assertEqual(resource_intent["domain"], "transport-resource-domain")
        self.assertIn("policy-map SLA-GUARD", netconfigs["PE1"])

    def test_resource_renderer_uses_inventory_quality_and_test_payloads(self) -> None:
        resource_intent = {
            "@type": "Intent",
            "domain": "transport-resource-domain",
            "expression": {
                "inventory": {
                    "serviceCharacteristic": [
                        {"name": "attachmentPoints", "value": ["EDGE-A", "EDGE-B", "EDGE-C"]},
                    ]
                },
                "objective": {
                    "metric": "latency",
                    "statistic": "p99",
                    "threshold": {"operator": "lte", "value": 35, "unit": "ms"},
                },
                "test": {
                    "testMeasure": "twamp-latency",
                    "probeProfile": {"targetBaseIp": "10.30.0.10", "frequencySeconds": 15},
                },
            },
        }

        netconfigs = resource_renderer.render_netconfig({"resource_intent": resource_intent})

        self.assertEqual(sorted(netconfigs), ["EDGE-A", "EDGE-B", "EDGE-C"])
        self.assertIn("remark latency-p99 lte 35ms", netconfigs["EDGE-A"])
        self.assertIn("ip sla 100", netconfigs["EDGE-A"])
        self.assertIn("udp-jitter 10.30.0.10 5000", netconfigs["EDGE-A"])
        self.assertIn("frequency 15", netconfigs["EDGE-A"])
        self.assertIn("ip sla 101", netconfigs["EDGE-B"])
        self.assertIn("udp-jitter 10.30.0.11 5000", netconfigs["EDGE-B"])
        self.assertIn("ip sla 102", netconfigs["EDGE-C"])
        self.assertIn("udp-jitter 10.30.0.12 5000", netconfigs["EDGE-C"])

    def test_resource_renderer_does_not_emit_metadata_as_config_nodes(self) -> None:
        resource_intent = {
            "expression": {
                "inventory": {
                    "source": "tmf-http-server",
                    "serviceCharacteristic": [{"name": "attachmentPoints", "value": ["PE1"]}],
                },
                "objective": {
                    "source": "tmf-http-server",
                    "statistic": "p95",
                    "threshold": {"operator": "lt", "value": 50, "unit": "ms"},
                },
                "test": {
                    "source": "tmf-http-server",
                    "testMeasure": "twamp-latency",
                    "probeProfile": {"targetBaseIp": "10.0.0.1", "frequencySeconds": 30},
                },
            }
        }

        netconfigs = resource_renderer.render_netconfig({"resource_intent": resource_intent})

        self.assertEqual(list(netconfigs), ["PE1"])


if __name__ == "__main__":
    unittest.main()
