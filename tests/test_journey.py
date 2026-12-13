"""Exercise private receipts over verified loopback HTTPS, including actual staff commands."""
import io
import json
import os
import ssl
from contextlib import closing, redirect_stdout
from datetime import datetime, timedelta
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from api import db, journey
from api.__main__ import local_server, main
from test_intake import HttpsFixture, running

BOOK = "/bookings"
STATUS = BOOK + "/status"
CALENDAR = BOOK + "/calendar"
CONTACT = dict(name="SYNTHETIC", phone="+8560000000000", consent_pdpa=True,
               consent_version="privacy-bkn-2026-12-13")


class GuestJourney(HttpsFixture):
    def setUp(self):
        super().setUp()
        self.settings.rate_limit = 50
        listener = running(self.server())
        port = listener.__enter__()
        self.addCleanup(listener.__exit__, None, None, None)
        self.base = f"https://127.0.0.1:{port}/api/v1"
        self.context = ssl.create_default_context(cafile=str(self.cert))
        self.day = db.now().date() + timedelta(days=2)
        if self.day.weekday() == 6:
            self.day += timedelta(days=1)
        with closing(db.connect(self.settings.db_path)) as con:
            db.seed_demo(con, 1, self.day)
        self.booking = dict(CONTACT, tracking_requested=True, service_id="mock-specialist",
                            visit_mode="clinic_telemedicine", slot_start=f"{self.day}T09:00:00+07:00")

    def send(self, path, body, expected=200, lang="th", media="application/json"):
        data = json.dumps(body).encode() if body is not None else None
        req = Request(self.base + path, data=data, headers={"Content-Type": media, "Accept-Language": lang})
        try:
            response = urlopen(req, context=self.context, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            self.assertEqual(response.code, expected)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            raw = response.read()
            if path == CALENDAR and expected == 200:
                self.assertEqual(response.headers.get_content_type(), "text/calendar")
                self.assertEqual(response.headers.get_filename(), "appointment.ics")
                return raw.decode()
            self.assertEqual(response.headers.get_content_type(), "application/json")
            return json.loads(raw)

    def receipt(self, **values):
        result = self.send(BOOK, dict(self.booking, **values), 201)
        self.assertEqual(result["status"], "pending")
        self.assertRegex(result["tracking_code"], "^[A-Z2-7]{26}$")
        return {k: result[k] for k in ("reference", "tracking_code")}

    def staff(self, *args):
        out = io.StringIO()
        with patch.dict(os.environ, BKN_DB_PATH=self.settings.db_path), redirect_stdout(out):
            main(list(args))
        return out.getvalue()

    def test_pending_confirmed_cancelled(self):
        info = self.receipt()
        progress = self.send(STATUS, info)
        self.assertEqual(set(progress), {"slot_start", "slot_end", "visit_mode", "status",
                                         "received_at", "updated_at", "calendar_available"})
        self.assertEqual(progress["status"], "pending")
        self.assertFalse(progress["calendar_available"])
        self.assertEqual(progress["visit_mode"], self.booking["visit_mode"])
        self.assertEqual(progress["slot_start"], self.booking["slot_start"])
        self.assertEqual(progress["slot_end"], f"{self.day}T09:30:00+07:00")
        missing = self.send(CALENDAR, info, 404)
        self.staff("set-status", info["reference"], "confirmed")
        progress = self.send(STATUS, info)
        self.assertEqual(progress["status"], "confirmed")
        self.assertTrue(progress["calendar_available"])
        self.staff("set-status", info["reference"], "cancelled")
        self.assertEqual(self.send(STATUS, info)["status"], "cancelled")
        self.assertEqual(self.send(CALENDAR, info, 404), missing)
        # Slot is released and reused. Stale staff actions cannot restore the old request.
        replacement = self.receipt(visit_mode="hospital_in_person")
        self.staff("set-status", info["reference"], "confirmed")
        self.assertEqual(self.send(STATUS, info)["status"], "cancelled")
        self.assertEqual(self.send(STATUS, replacement)["status"], "pending")

    def test_ics_is_private_localized_and_stable(self):
        info = self.receipt(note="SYNTHETIC-NOTE")
        self.staff("set-status", info["reference"], "confirmed")
        event = self.send(CALENDAR, info)
        self.assertEqual(self.send(CALENDAR, info), event)
        self.assertTrue(event.endswith("END:VCALENDAR\r\n"))
        lines = event.split("\r\n")
        self.assertTrue(all(len(line.encode()) <= 75 for line in lines))
        day = self.day.strftime("%Y%m%d")
        for field in ("BEGIN:VEVENT", "CLASS:PRIVATE", "SUMMARY:นัดหมาย", "STATUS:CONFIRMED",
                      f"DTSTART:{day}T020000Z", f"DTEND:{day}T023000Z"):
            self.assertIn(field, lines)
        self.assertIn("SUMMARY:ນັດໝາຍ", self.send(CALENDAR, info, lang="lo"))
        self.assertIn("SUMMARY:Appointment", self.send(CALENDAR, info, lang="en"))
        for secret in (*info.values(), CONTACT["name"], CONTACT["phone"], "mock-specialist", "clinic_telemedicine"):
            self.assertNotIn(secret, event)

    def test_private_code_only_issued_once(self):
        with self.assertLogs("bkn.api", "INFO") as logs:
            info = self.receipt()
        code = info["tracking_code"]
        self.assertNotIn(code, str(logs.output))
        self.assertNotIn(code, self.staff("list"))
        with closing(db.connect(self.settings.db_path)) as con:
            row = con.execute("SELECT * FROM bookings").fetchone()
            self.assertEqual(row["tracking_digest"], journey.digest(code))
            self.assertNotIn(code, str(tuple(row)))
        self.assertNotIn(code, json.dumps(self.send(STATUS, info)))
        old = self.send(BOOK, dict(self.booking, tracking_requested=False,
                                   slot_start=f"{self.day}T10:00:00+07:00"), 201)
        self.assertNotIn("tracking_code", old)
        self.send(STATUS, dict(info, reference=old["reference"]), 404)

    def test_private_reads_require_both_values(self):
        a = self.receipt()
        b = self.receipt(slot_start=f"{self.day}T10:00:00+07:00")
        for path in (STATUS, CALENDAR):
            self.send(path, None, 404)
            self.send(path, {"reference": a["reference"]}, 400)
            self.send(path, dict(a, phone=CONTACT["phone"]), 400)
            self.send(path + "?extra=1", a, 400)
            self.send(path, a, 400, media="text/plain")
            self.send(path, dict(a, tracking_code=["invalid"]), 400)
            wrong = self.send(path, dict(a, tracking_code=b["tracking_code"]), 404)
            self.assertEqual(wrong, self.send(path, dict(b, tracking_code=a["tracking_code"]), 404))
            self.assertEqual(wrong["error"]["code"], "not_found")
        self.send(BOOK, dict(self.booking, tracking_requested="yes"), 400)

    def test_cutoffs_and_removal(self):
        info = self.receipt()
        self.staff("set-status", info["reference"], "confirmed")
        start = datetime.fromisoformat(self.booking["slot_start"])
        with patch("api.db.now", return_value=start):
            self.assertFalse(self.send(STATUS, info)["calendar_available"])
            self.send(CALENDAR, info, 404)
        with patch("api.db.now", return_value=start + timedelta(hours=24, minutes=30)):
            self.send(STATUS, info, 404)
        with closing(db.connect(self.settings.db_path)) as con:
            con.execute("UPDATE bookings SET created_at = '2000-01-01T00:00:00+07:00'")
            db.purge_older_than(con, 1)
        self.send(STATUS, info, 404)
        self.send(CALENDAR, info, 404)

    def test_http_refuses_receipt_creation_and_lookup(self):
        info = self.receipt()
        with running(local_server(self.settings, "127.0.0.1", 0)) as port:
            self.base = f"http://127.0.0.1:{port}/api/v1"
            self.send(BOOK, self.booking, 400)
            self.send(STATUS, info, 400)
            self.send(CALENDAR, info, 400)

    def test_rate_limit_for_both_private_routes(self):
        info = self.receipt()
        self.settings.rate_limit = 1
        with running(self.server()) as port:
            self.base = f"https://127.0.0.1:{port}/api/v1"
            self.send(STATUS, info)
            for path in (STATUS, CALENDAR):
                self.assertEqual(self.send(path, info, 429)["error"]["code"], "rate_limited")

    def test_lao_travel_callback_reaches_staff_only(self):
        lead = dict(CONTACT, topic="other", preferred_language="lo", assistance="travel")
        result = self.send("/leads", lead, 201)
        self.assertEqual(list(result), ["id"])
        queue = self.staff("list")
        self.assertIn("other | lo | travel", queue)
        self.assertIn(result["id"], queue)
        for extra in ({"preferred_language": "invalid"}, {"assistance": None}, {"assistance": "unknown"}):
            self.send("/leads", dict(lead, **extra), 400)
        self.send("/leads", dict(CONTACT, topic="other"), 201)
        self.assertIn("other | - | -", self.staff("list"))
