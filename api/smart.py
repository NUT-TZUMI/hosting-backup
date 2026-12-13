"""Opt-in WSGI entry point for the new Rust slot finder. Existing routes stay on App."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import threading
from urllib.parse import parse_qsl

from .app import App, ApiError, PREFIX, RateLimiter, Settings

FINDER = "/slots/next"
FIELDS = {"service_id", "date", "visit_mode"}


def query_values(raw):
    if len(raw) > 2048:
        raise ApiError("validation_error")
    try:
        pairs = parse_qsl(raw, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=3)
    except ValueError:
        raise ApiError("validation_error") from None
    query = dict(pairs)
    if len(pairs) != len(query) or not query.keys() <= FIELDS:
        raise ApiError("validation_error")
    return query


class SmartApp(App):
    def __init__(self, settings=None, binary=None):
        super().__init__(settings)
        # Only the host config chooses the worker path. Do not search PATH.
        self.binary = Path(binary or os.environ["BKN_NEXT_SLOTS_BIN"]).resolve(strict=True)
        if not self.binary.is_file() or not os.access(self.binary, os.X_OK):
            raise ValueError("A compiled next-slots executable is required")
        self.searches = RateLimiter(30, 60)
        self.workers = threading.BoundedSemaphore(4)

    def route(self, method, path, environ):
        if method != "GET" or path.rstrip("/") != PREFIX + FINDER:
            return super().route(method, path, environ)
        if not self.searches.allow(self._client(environ)):
            raise ApiError("rate_limited")
        query = query_values(environ.get("QUERY_STRING", ""))
        if not self.workers.acquire(blocking=False):
            raise ApiError("rate_limited")
        try:
            return 200, self.suggest(query)
        finally:
            self.workers.release()

    def suggest(self, query):
        # Never forward a visitor's headers, request body or staff notification environment.
        request = {"database": str(Path(self.settings.db_path).resolve()), "query": query}
        try:
            proc = subprocess.run([str(self.binary)], input=json.dumps(request).encode(), env={},
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=2)
            result = json.loads(proc.stdout)
        except (ValueError, OSError, subprocess.SubprocessError):
            raise ApiError("server_error") from None
        if isinstance(result, list):
            return result
        if isinstance(result, dict) and result.get("code") in ("validation_error", "not_found"):
            raise ApiError(result["code"], result.get("field"))
        raise ApiError("server_error")


def preview(settings, binary, site, certfile, keyfile, port=0):
    """Use the existing private HTTPS setup, with the extended application."""
    from .__main__ import local_server, site_app

    if not certfile or not keyfile:
        raise ValueError("HTTPS certificate and key required for the private preview")
    server = local_server(settings, "127.0.0.1", port, site, certfile, keyfile)
    try:
        server.set_app(site_app(SmartApp(settings, binary), site, server.server_port))
        return server
    except BaseException:
        server.server_close()
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--site", type=Path, default=Path("site"))
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--certfile", type=Path, required=True)
    parser.add_argument("--keyfile", type=Path, required=True)
    args = parser.parse_args()
    with preview(Settings.from_env(), args.binary, args.site, args.certfile, args.keyfile, args.port) as listener:
        print(f"Private preview on https://127.0.0.1:{listener.server_port}/")
        listener.serve_forever()
