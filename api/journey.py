"""Private guest receipts. Only a digest of the random code is saved."""
from __future__ import annotations

import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from . import db


def new_code() -> str:
    return base64.b32encode(secrets.token_bytes(16)).decode("ascii").rstrip("=")


def digest(code: str) -> bytes:
    return hashlib.sha256(code.encode("ascii")).digest()


def lookup(conn, reference: str, code: str, calendar: bool, locale: str) -> dict | bytes | None:
    row = conn.execute(
        "SELECT b.tracking_digest, b.status, b.created_at, b.updated_at, b.slot_start, b.visit_mode, s.end_at "
        "FROM bookings b JOIN slots s ON s.id = b.slot_id WHERE b.reference = ?", (reference,)).fetchone()
    saved = row["tracking_digest"] if row else None
    if not secrets.compare_digest(digest(code), saved or bytes(32)) or not saved:
        return None
    now = db.now()
    start = datetime.fromisoformat(row["slot_start"])
    end = datetime.fromisoformat(row["end_at"])
    if now >= end + timedelta(hours=24):
        return None
    available = row["status"] == "confirmed" and start > now
    if calendar:
        if not available:
            return None
        # Opaque, stable across repeat downloads. Never expose the receipt or its stored digest.
        uid = hashlib.sha256(b"calendar:" + saved).hexdigest()[:32]
        return _event(uid, start, end, datetime.fromisoformat(row["updated_at"]), locale)
    result = dict(status=row["status"], received_at=row["created_at"], updated_at=row["updated_at"],
                  slot_start=row["slot_start"], slot_end=row["end_at"], calendar_available=available)
    if row["visit_mode"] is not None:
        result["visit_mode"] = row["visit_mode"]
    return result


def _event(uid: str, start: datetime, end: datetime, stamp: datetime, locale: str) -> bytes:
    def utc(value):
        return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    titles = {"th": "นัดหมาย", "lo": "ນັດໝາຍ", "en": "Appointment", "vi": "Lịch hẹn", "zh": "预约"}
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Appointments//Calendar 1.0//EN",
        "BEGIN:VEVENT", f"UID:{uid}@calendar.invalid", f"DTSTAMP:{utc(stamp)}",
        f"DTSTART:{utc(start)}", f"DTEND:{utc(end)}", "CLASS:PRIVATE", "STATUS:CONFIRMED",
        "SUMMARY:" + titles.get(locale, titles["th"]), "END:VEVENT", "END:VCALENDAR", "",
    ]
    return "\r\n".join(lines).encode("utf-8")
