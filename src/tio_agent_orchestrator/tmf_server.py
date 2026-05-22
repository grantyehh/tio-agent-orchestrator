from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .services import nl_to_tio, resource_renderer, tmf653, tmf657, tmf638, tmf921


ROUTES = {
    "/nl-to-tio": nl_to_tio.create_tio_intent,
    "/tmf921/service-intents": tmf921.create_service_intent,
    "/tmf638/service-inventory/resolve": tmf638.resolve_service_inventory,
    "/tmf657/service-quality/objectives": tmf657.build_quality_objective,
    "/tmf653/service-tests": tmf653.build_service_test,
    "/tmf921/resource-intents": tmf921.delegate_resource_intent,
    "/resource-domain/netconfig/render": resource_renderer.render_netconfig,
}


class TMFRequestHandler(BaseHTTPRequestHandler):
    server_version = "TIOAgentTMFServiceSimulator/0.1"

    def do_GET(self) -> None:
        if self.path == "/health":
            self._write_json({"status": "ok"})
            return
        self._write_json({"error": "not found"}, status=404)

    def do_HEAD(self) -> None:
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:
        handler = ROUTES.get(self.path)
        if handler is None:
            self._write_json({"error": "not found"}, status=404)
            return
        try:
            request = self._read_json()
            result = handler(request)
            if isinstance(result, dict):
                result = add_server_source(self.path, result)
            self._write_json(result)
        except Exception as exc:  # pragma: no cover - defensive server boundary
            self._write_json({"error": str(exc)}, status=500)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body) if body else {}
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        return data

    def _write_json(self, payload: dict[str, Any], *, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def add_server_source(path: str, result: dict[str, Any]) -> dict[str, Any]:
    if path == "/resource-domain/netconfig/render":
        return result
    return {"source": "tmf-http-server", **result}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local TMF service HTTP modules.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18080)
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), TMFRequestHandler)
    print(f"TMF service server listening on http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 130
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
