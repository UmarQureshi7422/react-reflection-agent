import contextlib
import html
import io
import os
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import ReActAgent, RuleBasedBrain


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        question = query.get("q", [""])[0][:200]

        trace = io.StringIO()
        if question:
            with contextlib.redirect_stdout(trace):
                ReActAgent(RuleBasedBrain()).run(question)

        page = f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReAct Agent Demo</title>
<h1>ReAct + Reflection Agent</h1>
<form method="get">
  <input name="q" size="40" maxlength="200" value="{html.escape(question)}"
         placeholder="Calculate (2+3)*4">
  <button>Run</button>
</form>
<pre style="white-space: pre-wrap">{html.escape(trace.getvalue())}</pre>
"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))