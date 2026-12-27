import http.server
import os
import socketserver
import threading
from collections.abc import Callable
from pathlib import Path

from inky_dash_common.logger import get_logger

logger = get_logger("inky_dash_common")


class _ReusableTCPServer(socketserver.TCPServer):
    # Lets a restarted feed bind straight away instead of failing with
    # "Address already in use" while the old connections sit in TIME_WAIT
    allow_reuse_address = True


def start_image_server(port: int, path_resolver: Callable[[str], Path | None]) -> None:
    """Serve images on port in a background thread.

    The port is bound before this returns, so if it is unavailable the OSError
    is raised here and the feed exits at start-up instead of running without a
    server. If the server stops unexpectedly later, the whole process exits so
    a supervisor such as systemd can restart it.
    """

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

    httpd = _ReusableTCPServer(("", port), _Handler)
    logger.info(f"Running server on port {port}")

    def _serve() -> None:
        try:
            httpd.serve_forever()
        except Exception as err:
            logger.exception(f"Image server stopped unexpectedly: {err}")
            # Exit the process, not just this thread, so the feed is restarted
            # rather than left running with nothing serving its images
            os._exit(1)

    threading.Thread(target=_serve, name="image-server", daemon=True).start()
