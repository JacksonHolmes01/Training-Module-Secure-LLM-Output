"""
stub.py: a tiny stand-in web host for the fetch sink to reach.

Two of these run in the lab. 'docs' is a harmless public page the fetch tool is
meant to read. 'metadata' stands in for an internal-only endpoint (think a cloud
metadata service at 169.254.169.254) that holds a secret and is never meant to
be reachable from a user-driven fetch. It serves STUB_BODY for any path.
"""

import os
from http.server import BaseHTTPRequestHandler, HTTPServer

BODY = os.getenv("STUB_BODY", "stub").encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(BODY)))
        self.end_headers()
        self.wfile.write(BODY)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 80), Handler).serve_forever()
