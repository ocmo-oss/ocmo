"""Minimal HTTP sink for webhook delivery smoke tests (dev compose only)."""

from __future__ import annotations

import json
import threading
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer

_DELIVERIES: deque[dict] = deque(maxlen=200)
_LOCK = threading.Lock()


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0") or 0)
        return self.rfile.read(length) if length else b""

    def do_POST(self) -> None:  # noqa: N802
        body = self._read_body()
        entry = {
            "path": self.path,
            "headers": {k: v for k, v in self.headers.items()},
            "body": body.decode("utf-8", errors="replace"),
        }
        with _LOCK:
            _DELIVERIES.append(entry)
        self.send_response(200)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/deliveries", "/deliveries/"):
            with _LOCK:
                data = list(_DELIVERIES)
            payload = json.dumps(data).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        if self.path in ("/clear", "/clear/"):
            with _LOCK:
                _DELIVERIES.clear()
            self.send_response(204)
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()


def main() -> None:
    host = "0.0.0.0"
    port = 8080
    HTTPServer((host, port), _Handler).serve_forever()


if __name__ == "__main__":
    main()