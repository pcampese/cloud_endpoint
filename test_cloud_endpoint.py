import io
import os
import socketserver
import sys
import threading
import unittest
import urllib.request
from PIL import Image

CLOUD_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CLOUD_DIR)

from renderer import render_dashboard_bytes
from api.dashboard import handler as DashboardHandler


class TestCloudEndpoint(unittest.TestCase):
    def test_01_font_bundled(self):
        font_path = os.path.join(CLOUD_DIR, "fonts", "arialbd.ttf")
        self.assertTrue(os.path.exists(font_path), "Bundled arialbd.ttf must exist for Linux cloud deploys")

    def test_02_render_landscape_bytes(self):
        png_bytes = render_dashboard_bytes(landscape=True)
        self.assertTrue(png_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        with Image.open(io.BytesIO(png_bytes)) as img:
            self.assertEqual(img.size, (600, 800))
            self.assertEqual(img.mode, "L")

    def test_03_http_handler_serves_png(self):
        with socketserver.TCPServer(("127.0.0.1", 0), DashboardHandler) as httpd:
            port = httpd.server_address[1]
            t = threading.Thread(target=httpd.handle_request, daemon=True)
            t.start()
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/dashboard_landscape.png?batt=88", timeout=15) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("Content-Type"), "image/png")
                body = resp.read()
                self.assertTrue(body.startswith(b"\x89PNG\r\n\x1a\n"))
                with Image.open(io.BytesIO(body)) as img:
                    self.assertEqual(img.size, (600, 800))
                    self.assertEqual(img.mode, "L")


if __name__ == "__main__":
    unittest.main(verbosity=2)
