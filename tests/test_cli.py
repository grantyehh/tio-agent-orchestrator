import tempfile
import unittest
from pathlib import Path

import tio_agent_orchestrator.cli as cli
from tio_agent_orchestrator.cli import main


class CLITests(unittest.TestCase):
    def test_cli_runs_scripted_agent_controller_and_writes_trace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            exit_code = main(
                [
                    "--controller",
                    "scripted",
                    "--nl",
                    "確保星河銀行總部到所有分點延遲 p95 小於 50ms",
                    "--out-dir",
                    tmp,
                ]
            )

            self.assertEqual(exit_code, 0)
            self.assertIn('"controller": "llm"', (Path(tmp) / "trace.json").read_text(encoding="utf-8"))
            self.assertTrue((Path(tmp) / "netconfig" / "PE1.cfg").exists())

    def test_cli_writes_operational_summary_for_tio_jsonld(self) -> None:
        fixture = Path(__file__).parent / "fixtures" / "tio_experiment" / "graphrag" / "TC002.jsonld"
        with tempfile.TemporaryDirectory() as tmp:
            exit_code = main(
                [
                    "--controller",
                    "rule",
                    "--jsonld",
                    str(fixture),
                    "--out-dir",
                    tmp,
                ]
            )

            summary = (Path(tmp) / "summary.json").read_text(encoding="utf-8")

            self.assertEqual(exit_code, 0)
            self.assertIn('"caseId": "intent-tc002"', summary)
            self.assertIn('"metric": "packet_loss"', summary)
            self.assertIn('"statistic": "p99"', summary)
            self.assertIn('"operator": "lt"', summary)
            self.assertIn('"value": 0.1', summary)
            self.assertIn('"usedFields"', summary)
            self.assertIn('"configHashes"', summary)

    def test_cli_uses_python_dotenv_loader(self) -> None:
        self.assertEqual(cli.load_dotenv.__module__, "dotenv.main")


if __name__ == "__main__":
    unittest.main()
