from http.server import BaseHTTPRequestHandler
import os
import sys
import urllib.parse

# Ensure root directory (where renderer.py lives) is importable in Vercel
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from renderer import render_dashboard_bytes


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        landscape = query.get("orientation", ["landscape"])[0] != "portrait"

        if "batt" in query:
            print(f"Kindle polled - Battery: {query['batt'][0]}%")

        try:
            png_bytes = render_dashboard_bytes(landscape=landscape)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(png_bytes)))
            self.send_header("Cache-Control", "public, max-age=300")
            self.end_headers()
            self.wfile.write(png_bytes)
        except Exception as exc:
            msg = f"Dashboard render failed: {exc}".encode("utf-8")
            self.send_response(500)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
