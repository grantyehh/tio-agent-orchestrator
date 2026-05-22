import subprocess
import sys
import time
import unittest
import urllib.request

from tio_agent_orchestrator.orchestrator import run_agentic_flow
from tio_agent_orchestrator.tools.http_tmf import build_http_tools


class HttpToolBackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.base_url = "http://127.0.0.1:18080"
        cls.server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "tio_agent_orchestrator.tmf_server",
                "--host",
                "127.0.0.1",
                "--port",
                "18080",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"{cls.base_url}/health", timeout=0.2) as response:
                    if response.status == 200:
                        return
            except OSError:
                if cls.server.poll() is not None:
                    stderr = cls.server.stderr.read() if cls.server.stderr else ""
                    if "PermissionError" in stderr:
                        raise unittest.SkipTest("Local sandbox does not allow binding a test HTTP port.")
                    raise RuntimeError(f"TMF test server exited early: {stderr}")
                time.sleep(0.1)
        raise RuntimeError("TMF test server did not become healthy.")

    @classmethod
    def tearDownClass(cls) -> None:
        if not hasattr(cls, "server"):
            return
        cls.server.terminate()
        try:
            cls.server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.server.kill()

    def test_agentic_flow_uses_http_tmf_server_outputs(self) -> None:
        result = run_agentic_flow(
            nl="確保星河銀行總部到所有分點延遲 p95 小於 50ms",
            tools=build_http_tools(self.base_url),
            max_steps=10,
        )

        self.assertEqual(result.status, "generated")
        self.assertEqual(result.service_intent["source"], "tmf-http-server")
        self.assertEqual(result.inventory["source"], "tmf-http-server")
        self.assertIn("policy-map SLA-GUARD", result.netconfigs["PE1"])


if __name__ == "__main__":
    unittest.main()
