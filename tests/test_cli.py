import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()

