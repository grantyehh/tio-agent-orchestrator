import ast
import unittest
from pathlib import Path

from tio_agent_orchestrator import tmf_server


class TMFServerModuleTests(unittest.TestCase):
    def test_http_server_does_not_import_mock_tmf(self) -> None:
        source = Path("src/tio_agent_orchestrator/tmf_server.py").read_text(encoding="utf-8")
        tree = ast.parse(source)

        imported_modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported_modules.append(node.module or "")

        self.assertNotIn("tio_agent_orchestrator.tools.mock_tmf", imported_modules)
        self.assertNotIn("tools.mock_tmf", imported_modules)
        self.assertNotIn("mock_tmf", source)

    def test_server_does_not_add_source_as_a_netconfig_node(self) -> None:
        response = tmf_server.add_server_source(
            "/resource-domain/netconfig/render",
            {"PE1": "policy-map SLA-GUARD"},
        )

        self.assertEqual(response, {"PE1": "policy-map SLA-GUARD"})


if __name__ == "__main__":
    unittest.main()
