"""Command line for the clinic API. Run from the repository root:

  python -m api migrate                      create or update the database
  python -m api seed-demo                    add sample services and slots (fake data, for testing)
  python -m api serve --site site            run the API, and the website, on http://127.0.0.1:8080
  python -m api open-slots SERVICE DATE FROM TO [--capacity N]   open real slots (staff)
  python -m api list                         new bookings and leads (staff, shows personal data)
  python -m api set-status REFERENCE confirmed|cancelled          (staff)
  python -m api purge --days N               delete bookings and leads older than N days (Q-06)

The database path comes from BKN_DB_PATH (default data/private/bkn.sqlite, never committed).
"""
from __future__ import annotations

import argparse
import logging
import mimetypes
import sys
from datetime import date, time
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from . import db
from .app import PREFIX, App, Settings


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _QuietHandler(WSGIRequestHandler):
    def log_message(self, fmt, *args):  # log method and path only: never query strings
        sys.stderr.write("%s %s\n" % (self.command, self.path.split("?")[0]))


def site_app(api: App, root: Path):
    """Serve the static site next to the API, for local testing. HTML pages get
    window.BKN_API_BASE so the forms talk to this API instead of site/mock/."""
    root = root.resolve()
    inject = b'<head>\n  <script>window.BKN_API_BASE = "' + PREFIX.encode() + b'";</script>'

    def handler(environ, start_response):
        path = environ.get("PATH_INFO", "/")
        if path.startswith(PREFIX + "/") or environ.get("REQUEST_METHOD") not in ("GET", "HEAD"):
            return api(environ, start_response)
        target = (root / path.lstrip("/")).resolve()
        if root not in target.parents and target != root:
            target = root / "404.html"
        if target.is_dir():
            if not path.endswith("/"):
                start_response("301 Moved Permanently", [("Location", path + "/")])
                return [b""]
            target = target / "index.html"
        status = "200 OK"
        if not target.is_file():
            target, status = root / "404.html", "404 Not Found"
        data = target.read_bytes()
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if kind == "text/html":
            data = data.replace(b"<head>", inject, 1)
            kind += "; charset=utf-8"
        start_response(status, [("Content-Type", kind), ("Content-Length", str(len(data))), ("Cache-Control", "no-store")])
        return [data]

    return handler


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m api", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("migrate")
    seed = sub.add_parser("seed-demo")
    seed.add_argument("--days", type=int, default=14)
    serve = sub.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    serve.add_argument("--site", type=Path, help="also serve this folder (e.g. site) as the website")
    slots = sub.add_parser("open-slots")
    slots.add_argument("service_id")
    slots.add_argument("day", type=date.fromisoformat, help="YYYY-MM-DD")
    slots.add_argument("start", type=time.fromisoformat, help="HH:MM")
    slots.add_argument("end", type=time.fromisoformat, help="HH:MM")
    slots.add_argument("--capacity", type=int, default=1)
    sub.add_parser("list")
    status = sub.add_parser("set-status")
    status.add_argument("reference")
    status.add_argument("status", choices=["confirmed", "cancelled"])
    purge = sub.add_parser("purge")
    purge.add_argument("--days", type=int, required=True)
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    settings = Settings.from_env()
    conn = db.connect(settings.db_path)
    applied = db.migrate(conn)
    if args.cmd == "migrate":
        print("applied:", ", ".join(applied) or "nothing new")
    elif args.cmd == "seed-demo":
        db.seed_demo(conn, args.days)
        print("sample services and slots added (fake data)")
    elif args.cmd == "open-slots":
        n = db.open_slots(conn, args.service_id, args.day, args.start, args.end, args.capacity)
        print(f"opened {n} slots")
    elif args.cmd == "list":
        for r in conn.execute("SELECT reference, status, service_id, slot_start, visit_mode, name, phone, "
                              "preferred_language, note FROM bookings WHERE status = 'pending' ORDER BY slot_start"):
            print("BOOKING", *[v if v is not None else "-" for v in r], sep=" | ")
        for r in conn.execute("SELECT id, topic, name, phone, line_id, message, created_at FROM leads "
                              "WHERE status = 'new' ORDER BY created_at"):
            print("LEAD", *[v if v is not None else "-" for v in r], sep=" | ")
    elif args.cmd == "set-status":
        n = conn.execute("UPDATE bookings SET status = ?, updated_at = ? WHERE reference = ?",
                         (args.status, db.iso(db.now()), args.reference)).rowcount
        print("updated" if n else "no booking with that reference")
    elif args.cmd == "purge":
        b, l = db.purge_older_than(conn, args.days)
        print(f"deleted {b} bookings and {l} leads")
    elif args.cmd == "serve":
        conn.close()
        api = App(settings)
        app = site_app(api, args.site) if args.site else api
        with make_server(args.host, args.port, app, server_class=_Server, handler_class=_QuietHandler) as httpd:
            print(f"listening on http://{args.host}:{args.port}{'/' if args.site else PREFIX + '/health'}")
            httpd.serve_forever()
        return
    conn.close()


if __name__ == "__main__":
    main()
