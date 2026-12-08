"""Vercel Python entrypoint serving /, /data/jobs.json, /jobs, and /health."""
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jobfeed.feed import load, search
from jobfeed.server import _parse_bool

INDEX_PATH = ROOT / "index.html"
DATA_PATH = ROOT / "data" / "jobs.json"
_JOBS = load(str(DATA_PATH))


class handler(BaseHTTPRequestHandler):
    def _send_bytes(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status, payload):
        self._send_bytes(status, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8"))

    def do_GET(self):
        parsed = urlsplit(self.path)
        path = parsed.path

        if path in {"/", "/index.html"}:
            return self._send_bytes(200, "text/html; charset=utf-8", INDEX_PATH.read_bytes())
        if path == "/data/jobs.json":
            return self._send_bytes(200, "application/json; charset=utf-8", DATA_PATH.read_bytes())
        if path in {"/health", "/api/health"}:
            return self._send_json(200, {"status": "ok"})
        if path in {"/jobs", "/api/jobs"}:
            qs = parse_qs(parsed.query)
            city = qs.get("city", [None])[0]
            q = qs.get("q", [None])[0]
            fresher_only = _parse_bool(qs.get("fresher_only", [None])[0], default=True)
            return self._send_json(200, search(_JOBS, city=city, role_contains=q, fresher_only=fresher_only))

        return self._send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        return
