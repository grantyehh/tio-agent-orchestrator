import unittest

from tio_agent_orchestrator.services import nl_to_tio, resource_renderer, tmf653, tmf657, tmf638, tmf921


class ServiceModuleTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()

