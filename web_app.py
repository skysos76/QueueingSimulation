"""Local browser interface for the queue simulation."""

from __future__ import annotations

import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from queue_simulation import simulate


PAGE = Path(__file__).parent / "web" / "index.html"


class SimulationHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path != "/":
            self.send_error(404)
            return

        page = PAGE.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self) -> None:
        if self.path != "/api/simulate":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65_536:
                raise ValueError("Request body must be between 1 byte and 64 KB.")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")

            sim_time = float(payload.get("sim_time", 480))
            arrival_rate = float(payload.get("arrival_rate", 18 / 60))
            mean_service_time = float(payload.get("mean_service_time", 2.0))
            std_service_time = float(payload.get("std_service_time", 0.5))
            seed = int(payload.get("seed", 42))
            if not all(
                math.isfinite(value)
                for value in (sim_time, arrival_rate, mean_service_time, std_service_time)
            ):
                raise ValueError("Simulation parameters must be finite numbers.")

            results, metrics = simulate(
                sim_time=sim_time,
                arrival_rate=arrival_rate,
                mean_service_time=mean_service_time,
                std_service_time=std_service_time,
                seed=seed,
            )
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            self._send_json({"error": str(error)}, status=400)
            return

        self._send_json(
            {
                "sim_time": sim_time,
                "metrics": metrics,
                "products": results.to_dict(orient="records"),
            }
        )

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the queue simulation in a browser.")
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind (default: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000).")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), SimulationHandler)
    print(f"Queue simulation is available at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping web server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
