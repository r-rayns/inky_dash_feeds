import http.server
import socketserver
from collections.abc import Callable
from pathlib import Path

from inky_dash_common.logger import get_logger

logger = get_logger("inky_dash_common")


def serve_image(port: int, path_resolver: Callable[[str], Path | None]) -> None:
    class _Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            file_path = path_resolver(self.path)
            if file_path is not None:
                with open(file_path, "rb") as f:
                    self.send_response(200)
                    self.send_header("Content-type", "image/png")
                    self.end_headers()
                    self.wfile.write(f.read())
            else:
                self.send_error(403, "Forbidden")

    logger.info(f"Running server on port {port}")
    try:
        with socketserver.TCPServer(("", port), _Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped by keyboard interrupt")
    except Exception as err:
        logger.error(f"Unexpected error {err}")
