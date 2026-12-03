"""Serve web/ on a free local port for the browser tests (same as `python -m http.server`)."""
import functools
import os
import http.server
import threading

import pytest

from src.common import ROOT


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def web_url():
    # Set WEB_URL to test a deployed copy instead, e.g. the GitHub Pages site.
    if os.environ.get("WEB_URL"):
        yield os.environ["WEB_URL"].rstrip("/")
        return
    handler = functools.partial(QuietHandler, directory=str(ROOT / "web"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
