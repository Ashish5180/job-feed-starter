"""Minimal HTTP server exposing GET /jobs?city=...&q=..."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def _parse_bool(val, default=True):
    if val is None:
        return default
    return val.strip().lower() not in {"0", "false", "no"}


def make_handler(jobs):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlsplit(self.path)
            if parsed.path == "/health":
                return self._send_json(200, {"status": "ok"})
            if parsed.path not in {"/jobs", "/api/jobs"}:
                return self._send_json(404, {"error": "Not found"})

            qs = parse_qs(parsed.query)
            city = qs.get("city", [None])[0]
            q = qs.get("q", [None])[0]
            fresher_only = _parse_bool(qs.get("fresher_only", [None])[0], default=True)
            results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
            return self._send_json(200, results)

        def log_message(self, format, *args):
            return

    return Handler


def create_server(host="127.0.0.1", port=8000, jobs=None):
    data = jobs if jobs is not None else load(str(DEFAULT_DATA_PATH))
    return ThreadingHTTPServer((host, port), make_handler(data))


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = create_server(host="0.0.0.0", port=port)
    print(f"Serving jobfeed on http://0.0.0.0:{port}/jobs", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
