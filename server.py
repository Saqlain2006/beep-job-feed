"""Minimal HTTP server exposing GET /jobs backed by jobfeed.feed.search."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "jobs.json")
JOBS = load(DATA_PATH)


def _parse_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"false", "0", "no"}


def route_request(raw_path):
    """Route an HTTP GET path+query to (status_code, json_payload)."""
    parsed = urlparse(raw_path)
    if parsed.path == "/health":
        return 200, {"status": "ok"}
    if parsed.path != "/jobs":
        return 404, {"error": "Not found"}

    params = parse_qs(parsed.query)
    city = params.get("city", [None])[0]
    role_contains = params.get("q", [None])[0]
    fresher_only = _parse_bool(params.get("fresher_only", [None])[0], default=True)
    results = search(JOBS, city=city, role_contains=role_contains, fresher_only=fresher_only)
    return 200, results


class JobFeedHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        status, payload = route_request(self.path)
        self._send_json(status, payload)

    def log_message(self, format, *args):
        return


def create_server(host="0.0.0.0", port=8000):
    return ThreadingHTTPServer((host, port), JobFeedHandler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = create_server(port=port)
    print(f"Serving job feed API on http://localhost:{port}/jobs")
    server.serve_forever()
