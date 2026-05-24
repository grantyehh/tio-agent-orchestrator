import json
import unittest
from pathlib import Path

from tio_agent_orchestrator.orchestrator import run_agentic_flow


FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "tio_experiment"
METHODS = ["graphrag", "llm_only", "kge", "kag"]


class TIOExperimentFixtureTests(unittest.TestCase):
    def test_all_tio_experiment_jsonld_fixtures_render_config(self) -> None:
        failures: list[str] = []

        for method in METHODS:
            paths = sorted((FIXTURE_ROOT / method).glob("TC*.jsonld"))
            self.assertEqual(len(paths), 20, f"{method} fixture count")
            for path in paths:
                with self.subTest(method=method, case=path.stem):
                    tio_jsonld = json.loads(path.read_text(encoding="utf-8"))
                    result = run_agentic_flow(tio_jsonld=tio_jsonld, max_steps=10)
                    if result.status != "generated" or not result.netconfigs:
                        failures.append(f"{method}/{path.name}: status={result.status} errors={result.errors}")
                    else:
                        self.assertIn("policy-map SLA-GUARD", next(iter(result.netconfigs.values())))

        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
