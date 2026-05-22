import os
import tempfile
import unittest
from pathlib import Path

from tio_agent_orchestrator.env import load_dotenv


class DotEnvTests(unittest.TestCase):
    def test_load_dotenv_sets_missing_values_without_overriding_existing_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "OPENAI_API_KEY=from-file",
                        "OPENAI_MODEL=gpt-test",
                        "IGNORED_LINE",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            original_key = os.environ.get("OPENAI_API_KEY")
            original_model = os.environ.get("OPENAI_MODEL")
            try:
                os.environ["OPENAI_API_KEY"] = "from-env"
                os.environ.pop("OPENAI_MODEL", None)

                loaded = load_dotenv(env_path)

                self.assertEqual(loaded, {"OPENAI_MODEL": "gpt-test"})
                self.assertEqual(os.environ["OPENAI_API_KEY"], "from-env")
                self.assertEqual(os.environ["OPENAI_MODEL"], "gpt-test")
            finally:
                if original_key is None:
                    os.environ.pop("OPENAI_API_KEY", None)
                else:
                    os.environ["OPENAI_API_KEY"] = original_key
                if original_model is None:
                    os.environ.pop("OPENAI_MODEL", None)
                else:
                    os.environ["OPENAI_MODEL"] = original_model


if __name__ == "__main__":
    unittest.main()

