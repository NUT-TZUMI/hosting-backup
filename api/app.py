"""BKN Clinic Mukdahan website API, contract docs/openapi.yaml v0.2 (T-104).

A WSGI application on the Python standard library and SQLite: no packages, no accounts, no paid
services. Any WSGI server can host it; `python -m api serve` runs a small local one.

Privacy rules kept here (AGENTS.md, API_CONTRACT.md):
- success and error bodies never echo personal data (name, phone, LINE id, note, message);
- logs record only references and ids, never request bodies;
- no IP address is stored (it is used in memory for the rate limit only).
"""
from __future__ import annotations

import json
import logging
import os
import re
import secrets
import threading
import time as _time
from dataclasses import dataclass, field
from datetime import date, datetime
from urllib.parse import parse_qs

from . import db, journey
from .messages import STATUS, message, pick_locale

log = logging.getLogger("bkn.api")

PREFIX = "/api/v1"
MAX_BODY = 16 * 1024
VISIT_MODES = ("hospital_in_person", "clinic_telemedicine")
LANGS = ("th", "en", "lo", "zh", "vi")
ASSISTANCE = ("travel", "referral", "telemedicine", "vaccine", "insurance-claim", "service-info")
TOPICS = ("booking", "checkup-package", "other")
PHONE = re.compile(r"\+?[0-9](?: ?[0-9]){8,14}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
REF_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # no 0/O, 1/I: easy to read over the phone


@dataclass
class Settings:
    db_path: str = "data/private/bkn.sqlite"
    consent_versions: tuple = ("privacy-bkn-2026-12-13",)
    allowed_origins: tuple = ()
    rate_limit: int = 5            # write requests (POST) per client ...
    rate_window: int = 600         # ... per this many seconds
    trust_proxy: bool = False      # read the client address from X-Forwarded-For (only behind your own proxy)

    @classmethod
    def from_env(cls, env=os.environ) -> "Settings":
        def items(name, default):
            raw = env.get(name)
            return tuple(x.strip() for x in raw.split(",") if x.strip()) if raw is not None else default
        limit, _, window = env.get("BKN_RATE_LIMIT", "5/600").partition("/")
        return cls(
            db_path=env.get("BKN_DB_PATH", cls.db_path),
            consent_versions=items("BKN_CONSENT_VERSIONS", cls.consent_versions),
            allowed_origins=items("BKN_ALLOWED_ORIGINS", ()),
            rate_limit=int(limit), rate_window=int(window or 600),
            trust_proxy=env.get("BKN_TRUST_PROXY", "") == "1",
        )


class ApiError(Exception):
    def __init__(self, code: str, field_name: str | None = None):
        super().__init__(code)
        self.code = code
        self.field = field_name


class RateLimiter:
    """In-memory sliding window. Restarting the server clears it, which is fine for spam control."""

    def __init__(self, limit: int, window: int):
        self.limit, self.window = limit, window
        self.hits: dict[str, list[float]] = {}
        self.lock = threading.Lock()

    def allow(self, key: str) -> bool:
        if self.limit <= 0:
            return True
        t = _time.monotonic()
        with self.lock:
            recent = [h for h in self.hits.get(key, []) if t - h < self.window]
            if len(recent) >= self.limit:
                self.hits[key] = recent
                return False
            recent.append(t)
            self.hits[key] = recent
            if len(self.hits) > 10000:  # drop idle clients so memory stays small
                self.hits = {k: v for k, v in self.hits.items() if v and t - v[-1] < self.window}
            return True


def notify(kind: str, ident: str) -> None:
    """Staff look up details privately. Only a generated reference leaves the server."""
    log.info("new %s %s", kind, ident)
    token, to = os.environ.get("BKN_LINE_CHANNEL_TOKEN"), os.environ.get("BKN_LINE_STAFF_TO")
    if token and to:
        label = {"booking": "คำขอนัดใหม่ (รอยืนยัน)", "lead": "คำขอติดต่อกลับใหม่"}[kind]
        text = f"{label} {ident}"
        threading.Thread(target=_line_push, args=(token, to, text, ident), daemon=True).start()


def _line_push(token: str, to: str, text: str, ident: str) -> None:
    """LINE Messaging API push. Failures are logged by reference only; the visitor's request is already saved."""
    import urllib.request
    body = json.dumps({"to": to, "messages": [{"type": "text", "text": text[:4900]}]}).encode("utf-8")
    req = urllib.request.Request(LINE_PUSH_URL, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            log.info("LINE push for %s: HTTP %s", ident, res.status)
    except Exception as e:  # noqa: BLE001
        log.warning("LINE push for %s failed: %s", ident, type(e).__name__)


LINE_PUSH_URL = "https://api.line.me/v2/bot/message/push"


class App:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings.from_env()
        self.limiter = RateLimiter(self.settings.rate_limit, self.settings.rate_window)
        conn = db.connect(self.settings.db_path)
        try:
            db.migrate(conn)
        finally:
            conn.close()

    # ---------- WSGI ----------
    def __call__(self, environ, start_response):
        locale = pick_locale(environ.get("HTTP_ACCEPT_LANGUAGE"))
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "") or "/"
        headers = self._cors(environ)
        if method == "OPTIONS":
            start_response("204 No Content", headers + [("Cache-Control", "no-store")])
            return [b""]
        try:
            status, body = self.route(method, path, environ)
        except ApiError as e:
            status, body = STATUS[e.code], self._error(e.code, locale, e.field)
        except Exception:  # noqa: BLE001 — never leak details to the visitor
            log.exception("unhandled error on %s %s", method, path)
            status, body = 500, self._error("server_error", locale)
        if status == 429:
            headers.append(("Retry-After", "60"))
        if isinstance(body, bytes):
            data = body
            content_type = "text/calendar; charset=utf-8"
            headers.append(("Content-Disposition", 'attachment; filename="appointment.ics"'))
        else:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            content_type = "application/json; charset=utf-8"
        start_response(f"{status} {_REASON.get(status, 'OK')}", headers + [
            ("Content-Type", content_type),
            ("Content-Length", str(len(data))),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
            ("Referrer-Policy", "no-referrer"),
        ])
        return [data]

    def _cors(self, environ):
        origin = environ.get("HTTP_ORIGIN")
        if origin and origin in self.settings.allowed_origins:
            return [("Access-Control-Allow-Origin", origin), ("Vary", "Origin"),
                    ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
                    ("Access-Control-Allow-Headers", "Content-Type, Accept, Accept-Language"),
                    ("Access-Control-Max-Age", "600")]
        return [("Vary", "Origin")]

    @staticmethod
    def _error(code, locale, field_name=None):
        err = {"code": code, "message": message(code, locale)}
        if field_name:
            err["field"] = field_name
        return {"error": err}

    def route(self, method, path, environ):
        if not path.startswith(PREFIX + "/"):
            raise ApiError("not_found")
        endpoint = path[len(PREFIX):].rstrip("/") or "/"
        locale = pick_locale(environ.get("HTTP_ACCEPT_LANGUAGE"))
        handlers = {
            ("GET", "/health"): lambda: (200, {"status": "ok"}),
            ("GET", "/services"): lambda: (200, self.services(locale)),
            ("GET", "/slots"): lambda: (200, self.slots(parse_qs(environ.get("QUERY_STRING", "")))),
            ("POST", "/bookings"): lambda: (201, self.create_booking(self._body(environ), environ)),
            ("POST", "/bookings/status"): lambda: (200, self.progress(environ, locale)),
            ("POST", "/bookings/calendar"): lambda: (200, self.progress(environ, locale, calendar=True)),
            ("POST", "/leads"): lambda: (201, self.create_lead(self._body(environ))),
        }
        handler = handlers.get((method, endpoint))
        if handler is None:
            raise ApiError("not_found")
        if method == "POST" and not self.limiter.allow(self._client(environ)):
            raise ApiError("rate_limited")
        return handler()

    def _client(self, environ):
        if self.settings.trust_proxy and environ.get("HTTP_X_FORWARDED_FOR"):
            return environ["HTTP_X_FORWARDED_FOR"].split(",")[0].strip()
        return environ.get("REMOTE_ADDR", "?")

    @staticmethod
    def _body(environ) -> dict:
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            raise ApiError("validation_error")
        if length <= 0 or length > MAX_BODY:
            raise ApiError("validation_error")
        try:
            data = json.loads(environ["wsgi.input"].read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise ApiError("validation_error")
        if not isinstance(data, dict):
            raise ApiError("validation_error")
        return data

    def _conn(self):
        return db.connect(self.settings.db_path)

    # ---------- GET ----------
    def services(self, locale):
        conn = self._conn()
        try:
            rows = conn.execute(
                "SELECT s.*, COALESCE(l.name, t.name) AS name, COALESCE(NULLIF(l.description, ''), t.description) AS description "
                "FROM services s JOIN service_texts t ON t.service_id = s.id AND t.locale = 'th' "
                "LEFT JOIN service_texts l ON l.service_id = s.id AND l.locale = ? "
                "WHERE s.active = 1 ORDER BY s.sort_order, s.id", (locale,)).fetchall()
        finally:
            conn.close()
        return [_service(r) for r in rows]

    def slots(self, query):
        service_id = _one(query, "service_id")
        day_text = _one(query, "date")
        if not service_id:
            raise ApiError("validation_error", "service_id")
        if not day_text or not DAY.fullmatch(day_text):
            raise ApiError("validation_error", "date")
        try:
            day = date.fromisoformat(day_text)
        except ValueError:
            raise ApiError("validation_error", "date")
        conn = self._conn()
        try:
            service = conn.execute("SELECT * FROM services WHERE id = ? AND active = 1", (service_id,)).fetchone()
            if service is None:
                raise ApiError("not_found", "service_id")
            if not service["bookable_online"]:
                return []
            rows = conn.execute(
                "SELECT s.start_at, s.end_at, s.capacity, "
                "(SELECT COUNT(*) FROM bookings b WHERE b.slot_id = s.id AND b.status != 'cancelled') AS taken "
                "FROM slots s WHERE s.service_id = ? AND substr(s.start_at, 1, 10) = ? ORDER BY s.start_at",
                (service_id, day.isoformat())).fetchall()
        finally:
            conn.close()
        current = db.now()
        return [{"start": r["start_at"], "end": r["end_at"], "service_id": service_id,
                 "available": r["taken"] < r["capacity"] and datetime.fromisoformat(r["start_at"]) > current}
                for r in rows]

    # ---------- POST ----------
    def _consent(self, body):
        if body.get("consent_pdpa") is not True:
            raise ApiError("consent_required", "consent_pdpa")
        version = body.get("consent_version")
        if not isinstance(version, str) or not version.strip() or len(version) > 64:
            raise ApiError("consent_required", "consent_version")
        if version not in self.settings.consent_versions:
            raise ApiError("consent_required", "consent_version")
        return version

    @staticmethod
    def _private_request(environ):
        if environ.get("wsgi.url_scheme") != "https" or environ.get("QUERY_STRING"):
            raise ApiError("validation_error")
        if environ.get("CONTENT_TYPE", "").split(";")[0].strip().lower() != "application/json":
            raise ApiError("validation_error")

    def progress(self, environ, locale, calendar=False):
        self._private_request(environ)
        body = self._body(environ)
        if set(body) != {"reference", "tracking_code"}:
            raise ApiError("validation_error")
        ref, code = body["reference"], body["tracking_code"]
        if not isinstance(ref, str) or not re.fullmatch(rf"BKN-[{REF_ALPHABET}]{{5}}", ref):
            raise ApiError("validation_error")
        if not isinstance(code, str) or not re.fullmatch(r"[A-Z2-7]{26}", code):
            raise ApiError("validation_error")
        conn = self._conn()
        try:
            result = journey.lookup(conn, ref, code, calendar, locale)
        finally:
            conn.close()
        if result is None:
            raise ApiError("not_found")
        return result

    def create_booking(self, body, environ):
        requested = body.get("tracking_requested", False)
        if not isinstance(requested, bool):
            raise ApiError("validation_error", "tracking_requested")
        if requested:
            self._private_request(environ)
        code = journey.new_code() if requested else None
        service_id = _text(body, "service_id", 100, required=True)
        slot_start = _when(body.get("slot_start"))
        name = _text(body, "name", 100, required=True)
        phone = _phone(body, required=True)
        lang = body.get("preferred_language", "th")
        if lang not in LANGS:
            raise ApiError("validation_error", "preferred_language")
        note = _text(body, "note", 500)
        mode = body.get("visit_mode")
        if mode is not None and mode not in VISIT_MODES:
            raise ApiError("validation_error", "visit_mode")
        consent_version = self._consent(body)

        conn = self._conn()
        try:
            conn.execute("BEGIN IMMEDIATE")  # one writer at a time: two visitors cannot take the last place
            try:
                service = conn.execute("SELECT * FROM services WHERE id = ? AND active = 1", (service_id,)).fetchone()
                if service is None or not service["bookable_online"]:
                    raise ApiError("validation_error", "service_id")
                modes = [m for m in service["visit_modes"].split(",") if m]
                if modes and mode not in modes:
                    raise ApiError("validation_error", "visit_mode")
                if not modes and mode is not None:
                    raise ApiError("validation_error", "visit_mode")
                start_text = db.iso(slot_start)
                slot = conn.execute(
                    "SELECT s.*, (SELECT COUNT(*) FROM bookings b WHERE b.slot_id = s.id AND b.status != 'cancelled') AS taken "
                    "FROM slots s WHERE s.service_id = ? AND s.start_at = ?", (service_id, start_text)).fetchone()
                if slot is None or slot["taken"] >= slot["capacity"] or slot_start <= db.now():
                    raise ApiError("slot_unavailable", "slot_start")
                stamp = db.iso(db.now())
                for _ in range(5):
                    reference = "BKN-" + "".join(secrets.choice(REF_ALPHABET) for _ in range(5))
                    if conn.execute("SELECT 1 FROM bookings WHERE reference = ?", (reference,)).fetchone() is None:
                        break
                else:
                    raise RuntimeError("could not make a unique reference")
                conn.execute(
                    "INSERT INTO bookings (reference, slot_id, service_id, slot_start, visit_mode, name, phone, "
                    "preferred_language, note, consent_version, created_at, updated_at, tracking_digest) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (reference, slot["id"], service_id, start_text, mode, name, phone, lang, note, consent_version,
                     stamp, stamp, journey.digest(code) if code else None))
                conn.execute("COMMIT")
            except BaseException:
                conn.execute("ROLLBACK")
                raise
        finally:
            conn.close()
        notify("booking", reference)
        result = {"reference": reference, "status": "pending", "service_id": service_id, "slot_start": start_text}
        if code:
            result["tracking_code"] = code
        if mode is not None:
            result["visit_mode"] = mode
        return result

    def create_lead(self, body):
        name = _text(body, "name", 100, required=True)
        for key, choices in (("preferred_language", LANGS), ("assistance", ASSISTANCE)):
            if key in body and body[key] not in choices:
                raise ApiError("validation_error", key)
        topic = body.get("topic")
        if topic not in TOPICS:
            raise ApiError("validation_error", "topic")
        phone = _phone(body)
        line_id = _text(body, "line_id", 50)
        if phone is None and line_id is None:
            raise ApiError("validation_error", "phone")
        text = _text(body, "message", 1000)
        source = body.get("source_page")
        if source is not None:
            if not isinstance(source, str) or len(source) > 300:
                raise ApiError("validation_error", "source_page")
            source = re.split(r"[?#]", source, maxsplit=1)[0][:200] or None  # path only, never the query
        consent_version = self._consent(body)
        lead_id = "L-" + secrets.token_hex(5).upper()
        conn = self._conn()
        try:
            conn.execute(
                "INSERT INTO leads (id, name, phone, line_id, topic, message, source_page, consent_version, created_at, "
                "preferred_language, assistance) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (lead_id, name, phone, line_id, topic, text, source, consent_version, db.iso(db.now()),
                 body.get("preferred_language"), body.get("assistance")))
        finally:
            conn.close()
        notify("lead", lead_id)
        return {"id": lead_id}


# ---------- helpers ----------

def _service(r):
    out = {"id": r["id"], "name": r["name"], "duration_minutes": r["duration_minutes"],
           "bookable_online": bool(r["bookable_online"])}
    if r["description"]:
        out["description"] = r["description"]
    modes = [m for m in r["visit_modes"].split(",") if m]
    if modes:
        out["visit_modes"] = modes
    return out


def _one(query, key):
    values = query.get(key) or []
    return values[0].strip() if len(values) == 1 else None


def _text(body, key, max_len, required=False):
    value = body.get(key)
    if value is None:
        if required:
            raise ApiError("validation_error", key)
        return None
    if not isinstance(value, str) or len(value) > max_len:
        raise ApiError("validation_error", key)
    value = value.strip()
    if not value:
        if required or key == "line_id":  # contract: a line_id that is sent must not be blank
            raise ApiError("validation_error", key)
        return None
    return value


def _phone(body, required=False):
    value = body.get("phone")
    if value is None:
        if required:
            raise ApiError("validation_error", "phone")
        return None
    if not isinstance(value, str) or len(value) > 30 or not PHONE.fullmatch(value):
        raise ApiError("validation_error", "phone")
    return value


def _when(value) -> datetime:
    if not isinstance(value, str) or len(value) > 40:
        raise ApiError("validation_error", "slot_start")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ApiError("validation_error", "slot_start")
    if parsed.tzinfo is None:
        raise ApiError("validation_error", "slot_start")
    return parsed


_REASON = {200: "OK", 201: "Created", 400: "Bad Request", 404: "Not Found", 409: "Conflict",
           429: "Too Many Requests", 500: "Internal Server Error"}
