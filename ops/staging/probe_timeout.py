import logging
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import httpx

from support_tracker import updater


class SlowFeed(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(1.5)

    def log_message(self, _format, *_args):
        return


logging.basicConfig(level=logging.WARNING, format="%(message)s")
with ThreadingHTTPServer(("127.0.0.1", 0), SlowFeed) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    updater.FEED_BASE = f"http://127.0.0.1:{server.server_port}"
    try:
        with httpx.Client(timeout=0.25, trust_env=False) as client:
            outcomes = [
                updater.refresh_product(updater.database_path(), client, slug)
                for slug in updater.PRODUCTS
            ]
        if any(outcomes):
            raise SystemExit("A slow loopback feed unexpectedly refreshed a snapshot")
    finally:
        server.shutdown()
