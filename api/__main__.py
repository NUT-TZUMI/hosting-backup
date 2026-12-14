"""Command line for the clinic API. Run from the repository root:

  python -m api migrate                      create or update the database
  python -m api seed-demo                    add sample services and slots (fake data, for testing)
  python -m api serve [--certfile CERT --keyfile KEY]   run the API locally (the website does not use it)
  python -m api open-slots SERVICE DATE FROM TO [--capacity N]   open real slots (staff)
  python -m api list [--all]                 pending bookings and open leads (staff, shows personal data);
                                             --all also shows confirmed / cancelled bookings and closed leads
  python -m api set-status REFERENCE confirmed|cancelled          (staff)
  python -m api set-lead-status LEAD_ID contacted|closed          (staff)
  python -m api purge --days N               delete bookings and leads older than N days (Q-06)

The database path comes from BKN_DB_PATH (default data/private/bkn.sqlite, never committed).
"""
from __future__ import annotations

import argparse
import logging
import ssl
import sys
import unicodedata
from datetime import date, time
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from . import db
from .app import PREFIX, App, Settings


def shown(value) -> str:
    """One stored value for the staff listing, safe to print on a terminal. Control and format characters
    (escape codes, line breaks, bidi marks), the backslash and the column separator are shown as escapes,
    so a stored value cannot move the cursor, colour the screen, start a fake line or add a fake column.
    Thai and Lao letters print as they are."""
    if value is None:
        return "-"
    out = []
    for ch in str(value):
        if ch in "\\|":
            out.append("\\" + ch)
        elif unicodedata.category(ch)[0] in "CZ" and ch != " ":
            code = ord(ch)
            out.append(f"\\x{code:02x}" if code < 0x100 else f"\\u{code:04x}" if code < 0x10000 else f"\\U{code:08x}")
        else:
            out.append(ch)
    return "".join(out)


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _QuietHandler(WSGIRequestHandler):
    def log_message(self, fmt, *args):  # log method and path only: never query strings
        sys.stderr.write("%s %s\n" % (self.command, self.path.split("?")[0]))


def local_server(settings: Settings, host: str, port: int,
                 certfile: Path | None = None, keyfile: Path | None = None):
    """Build a local test server for the API alone (the static website does not call it)."""
    if bool(certfile) != bool(keyfile):
        raise ValueError("supply both --certfile and --keyfile")
    context = None
    if certfile:
        if host != "127.0.0.1":
            raise ValueError("private HTTPS requires --host 127.0.0.1")
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(certfile, keyfile)
    api = App(settings)
    server = make_server(host, port, api, server_class=_Server, handler_class=_QuietHandler)
    try:
        if context:
            server.socket = context.wrap_socket(server.socket, server_side=True)
            server.base_environ["HTTPS"] = "on"
        return server
    except BaseException:
        server.server_close()
        raise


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
    serve.add_argument("--certfile", type=Path, help="local certificate with IP SAN 127.0.0.1")
    serve.add_argument("--keyfile", type=Path, help="local certificate key outside the site and repo")
    slots = sub.add_parser("open-slots")
    slots.add_argument("service_id")
    slots.add_argument("day", type=date.fromisoformat, help="YYYY-MM-DD")
    slots.add_argument("start", type=time.fromisoformat, help="HH:MM")
    slots.add_argument("end", type=time.fromisoformat, help="HH:MM")
    slots.add_argument("--capacity", type=int, default=1)
    listing = sub.add_parser("list")
    listing.add_argument("--all", action="store_true", help="also show confirmed / cancelled bookings and closed leads")
    status = sub.add_parser("set-status")
    status.add_argument("reference")
    status.add_argument("status", choices=["confirmed", "cancelled"])
    lead_status = sub.add_parser("set-lead-status")
    lead_status.add_argument("lead_id", help="L-XXXXXXXXXX, as `list` shows it")
    lead_status.add_argument("status", choices=["contacted", "closed"])
    purge = sub.add_parser("purge")
    purge.add_argument("--days", type=int, required=True)
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    settings = Settings.from_env()
    if args.cmd == "serve":
        try:
            server = local_server(settings, args.host, args.port, args.certfile, args.keyfile)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        with server:
            scheme = "https" if args.certfile else "http"
            print(f"listening on {scheme}://{args.host}:{server.server_port}{PREFIX}/health")
            server.serve_forever()
        return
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
        # Default: the work still open (pending bookings; new and contacted leads). --all: everything.
        bookings = "" if args.all else "WHERE status = 'pending' "
        leads = "" if args.all else "WHERE status != 'closed' "
        for r in conn.execute("SELECT reference, status, service_id, slot_start, visit_mode, name, phone, "
                              f"preferred_language, note FROM bookings {bookings}ORDER BY slot_start"):
            print("BOOKING", *[shown(v) for v in r], sep=" | ")
        for r in conn.execute("SELECT id, status, topic, name, phone, line_id, reply_language, message, created_at FROM leads "
                              f"{leads}ORDER BY created_at"):
            print("LEAD", *[shown(v) for v in r], sep=" | ")
    elif args.cmd == "set-status":
        result = db.set_booking_status(conn, args.reference, args.status)
        if result == "full":   # round 9: never overbook a slot by confirming a booking again
            conn.close()
            print("refused: the slot is already full with other active bookings; nothing changed", file=sys.stderr)
            sys.exit(2)
        print("updated" if result == "updated" else "no booking with that reference")
    elif args.cmd == "set-lead-status":
        n = conn.execute("UPDATE leads SET status = ? WHERE id = ?", (args.status, args.lead_id)).rowcount
        print("updated" if n else "no lead with that id")
    elif args.cmd == "purge":
        b, l = db.purge_older_than(conn, args.days)
        print(f"deleted {b} bookings and {l} leads")
    conn.close()


if __name__ == "__main__":
    main()
