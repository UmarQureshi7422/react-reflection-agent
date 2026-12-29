import contextlib
import io
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from main import ReActAgent, RuleBasedBrain

# redirect_stdout affects the whole process, so run one agent at a time.
LOCK = threading.Lock()


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        question = query.get("q", [""])[0].strip()[:200]

        if not question:
            with open(os.path.join(ROOT, "web", "index.html"), "rb") as page:
                self._send(200, "text/html", page.read())
            return

        trace = io.StringIO()
        try:
            with LOCK, contextlib.redirect_stdout(trace):
                ReActAgent(RuleBasedBrain()).run(question)
            status, data = 200, {"trace": trace.getvalue()}
        except Exception as exc:
            status, data = 500, {"error": str(exc)}
        self._send(status, "application/json", json.dumps(data).encode("utf-8"))

    def _send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)