"""Run the real Rust worker through the optional HTTPS entry point."""
import json
import os
import ssl
import subprocess
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from datetime import timedelta
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from api import db, smart
from test_intake import SITE, running

BINARY = os.environ.get("BKN_NEXT_SLOTS_BIN")


@unittest.skipUnless(BINARY, "run in Rust checks with BKN_NEXT_SLOTS_BIN set")
class NextSlots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.cert, cls.key = cls.root / "cert.pem", cls.root / "key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1",
                        "-keyout", str(cls.key), "-out", str(cls.cert)], check=True, capture_output=True)

    def setUp(self):
        env = patch.dict(os.environ, BKN_LINE_CHANNEL_TOKEN="", BKN_LINE_STAFF_TO="")
        env.start()
        self.addCleanup(env.stop)
        self.settings = smart.Settings(db_path=str(self.root / (self._testMethodName + ".sqlite")), rate_limit=20)
        self.ctx = ssl.create_default_context(cafile=str(self.cert))
        self.server = smart.preview(self.settings, BINARY, SITE, self.cert, self.key)
        active = running(self.server)
        self.base = f"https://127.0.0.1:{active.__enter__()}"
        self.addCleanup(active.__exit__, None, None, None)
        self.day = db.now().date() + timedelta(days=1)
        if self.day.weekday() == 6:
            self.day += timedelta(days=1)
        with closing(db.connect(self.settings.db_path)) as con:
            db.seed_demo(con, 15, self.day)
        self.query = dict(service_id="mock-specialist", date=str(self.day), visit_mode="clinic_telemedicine")

    def api(self, path, status=200, data=None):
        req = Request(self.base + "/api/v1/" + path, data=json.dumps(data).encode() if data else None,
                      headers={"Content-Type": "application/json", "Accept-Language": "lo"})
        try:
            res = urlopen(req, context=self.ctx, timeout=5)
        except HTTPError as exc:
            res = exc
        with res:
            self.assertEqual(res.code, status)
            self.assertEqual(res.headers["Cache-Control"], "no-store")
            return json.load(res)

    def find(self, **change):
        return self.api("slots/next?" + urlencode(dict(self.query, **change)))

    def reserve(self, slot, mode, status=201):
        return self.api("bookings", status, dict(
            name="SYNTHETIC", phone="+8560000000000", visit_mode=mode, slot_start=slot["start"],
            service_id=slot["service_id"], consent_pdpa=True, consent_version="privacy-bkn-2026-12-13"))

    def test_existing_site_and_suggestions_do_not_hold_an_appointment(self):
        with urlopen(self.base + "/lo/booking/", context=self.ctx, timeout=5) as page:
            self.assertIn(f'content="{self.base}/api/v1"', page.read().decode())
        rows = self.find()
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({r["start"][:10] for r in rows}), 3)
        self.assertTrue(all(r["available"] for r in rows))
        self.assertTrue(all(set(r) == {"start", "end", "service_id", "available"} for r in rows))
        self.assertEqual(rows[0]["start"], f"{self.day}T09:00:00+07:00")
        self.assertEqual(self.find(), rows)
        with closing(db.connect(self.settings.db_path)) as con:
            self.assertEqual(con.execute("SELECT count(*) FROM bookings").fetchone()[0], 0)
            self.assertEqual(con.execute("SELECT count(*) FROM leads").fetchone()[0], 0)

    def test_both_routes_share_capacity_and_cancellation_reopens(self):
        with closing(db.connect(self.settings.db_path)) as con:
            con.execute("UPDATE slots SET capacity=2 WHERE service_id='mock-specialist'")
        first = self.find()[0]
        pending = self.reserve(first, "hospital_in_person")
        self.assertEqual(pending["status"], "pending")
        self.assertEqual(self.find()[0], first)
        self.reserve(first, "clinic_telemedicine")
        self.assertNotEqual(self.find()[0], first)
        self.reserve(first, "hospital_in_person", 409)
        with closing(db.connect(self.settings.db_path)) as con:
            con.execute("UPDATE bookings SET status='confirmed'")
        self.assertNotEqual(self.find()[0], first)
        with closing(db.connect(self.settings.db_path)) as con:
            con.execute("UPDATE bookings SET status='cancelled' WHERE reference=?", (pending["reference"],))
        self.assertEqual(self.find()[0], first)

    def test_skip_a_full_day_and_return_empty_when_none(self):
        with closing(db.connect(self.settings.db_path)) as con:
            con.execute("DELETE FROM slots WHERE service_id='mock-specialist' AND start_at != ?",
                        (f"{self.day}T09:00:00+07:00",))
        first = self.find()[0]
        self.reserve(first, "clinic_telemedicine")
        self.assertEqual(self.find(), [])
        self.assertEqual(self.api(f"slots/next?service_id=mock-phone-only&date={self.day}"), [])
        with closing(db.connect(self.settings.db_path)) as con:
            db.seed_demo(con, 4, self.day + timedelta(days=1))
        self.assertGreater(self.find()[0]["start"][:10], str(self.day))

    def test_invalid_and_unavailable_inputs(self):
        base = f"slots/next?service_id=mock-specialist&date={self.day}"
        for suffix in ("", "&visit_mode=invalid", "&date=2030-01-01", "&unexpected=1", "&visit_mode="):
            self.assertEqual(self.api(base + suffix, 400)["error"]["code"], "validation_error")
        self.api(f"slots/next?service_id=missing&date={self.day}", 404)
        self.api("slots/next?service_id=mock-general&date=2030-02-30", 400)
        self.api("slots/next", 404, data={"test": True})
        self.assertTrue(self.api(f"slots/next?service_id=mock-general&date={self.day}"))

    def test_worker_failure_leaves_normal_booking_available(self):
        with patch("api.smart.subprocess.run", side_effect=subprocess.TimeoutExpired("finder", 2)):
            error = self.api("slots/next?" + urlencode(self.query), 500)
            self.assertEqual(error["error"]["code"], "server_error")
            slots = self.api(f"slots?service_id=mock-specialist&date={self.day}")
            self.assertEqual(self.reserve(slots[0], "clinic_telemedicine")["status"], "pending")

    def test_search_limit_is_separate_from_writes(self):
        first = self.find()[0]
        for _ in range(29):
            self.api("slots/next", 400)
        self.api("slots/next?" + urlencode(self.query), 429)
        self.assertEqual(self.reserve(first, "hospital_in_person")["status"], "pending")
