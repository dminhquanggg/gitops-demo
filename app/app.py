import os
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = "v1"
FAIL = os.environ.get("FAIL", "false") == "true"

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            code, body = 200, "ok"
        elif FAIL:
            code, body = 500, "loi co y"
        else:
            code, body = 200, "version=" + VERSION
        self.send_response(code)
        self.end_headers()
        self.wfile.write(body.encode())
    def log_message(self, *a):
        pass

HTTPServer(("", 8080), H).serve_forever()