"""API tests (T-104). Every response body is checked against docs/openapi.yaml.
Run: python -m unittest discover -s tests -p 'test_api.py' -v. Uses a temporary database and fake data only."""
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from datetime import datetime, time, timedelta
from pathlib import Path
from unittest.mock import patch

import yaml
from openapi_schema_validator import OAS30Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api import db  # noqa: E402
from api.app import App, Settings  # noqa: E402

DOC = yaml.safe_load((ROOT / "docs/openapi.yaml").read_text())
SECRET_NAME, SECRET_PHONE = "SYNTHETIC-NAME-123", "+856 20 5555 0000"


def schema_for(path, method, status):
    op = DOC["paths"][path][method]
    resp = op["responses"][str(status)]
    if "$ref" in resp:
        resp = DOC["components"]["responses"][resp["$ref"].rsplit("/", 1)[1]]
    return resp["content"]["application/json"]["schema"]


class ApiTest(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, BKN_LINE_CHANNEL_TOKEN="", BKN_LINE_STAFF_TO="")
        env.start()
        self.addCleanup(env.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = Settings(db_path=str(Path(self.tmp.name) / "t.sqlite"),
                                 allowed_origins=("https://example.test",), rate_limit=50)
        self.app = App(self.settings)
        conn = db.connect(self.settings.db_path)
        db.seed_demo(conn, days=3, today=db.now().date() + timedelta(days=1))
        self.day = (db.now().date() + timedelta(days=1))
        if self.day.weekday() == 6:
            self.day += timedelta(days=1)
        conn.close()

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, method, path, body=None, headers=None, raw=None, content_type="application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else b"")
        path, _, query = path.partition("?")
        env = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": query,
               "CONTENT_LENGTH": str(len(data)), "wsgi.input": io.BytesIO(data), "REMOTE_ADDR": "203.0.113.1"}
        if content_type is not None:
            env["CONTENT_TYPE"] = content_type
        for k, v in (headers or {}).items():
            env["HTTP_" + k.upper().replace("-", "_")] = v
        out = {}

        def start(status, hdrs):
            out["status"], out["headers"] = int(status.split()[0]), dict(hdrs)
        chunks = self.app(env, start)
        text = b"".join(chunks).decode()
        return out["status"], (json.loads(text) if text else None), out["headers"]

    def check(self, path, method, status, body):
        validator = OAS30Validator(dict(schema_for(path, method, status), components=DOC["components"]))
        errors = list(validator.iter_errors(body))
        self.assertEqual(errors, [], f"{method} {path} {status} does not match the contract")

    def first_slot(self, service="mock-general"):
        st, slots, _ = self.call("GET", f"/api/v1/slots?service_id={service}&date={self.day}")
        self.assertEqual(st, 200)
        return next(s for s in slots if s["available"])

    def booking(self, **extra):
        slot = self.first_slot(extra.pop("service", "mock-general"))
        body = dict(service_id=slot["service_id"], slot_start=slot["start"], name=SECRET_NAME, phone=SECRET_PHONE,
                    consent_pdpa=True, consent_version="privacy-bkn-2026-12-13b")
        body.update(extra)
        return body

    def test_consent_versions_current_and_previous_notice(self):
        """T-218 changed the privacy notice (it names WhatsApp): the new id is accepted, the first text still is
        (a page cached before the change), anything else is refused."""
        for version, ok in (("privacy-bkn-2026-12-13b", True), ("privacy-bkn-2026-12-13", True), ("privacy-draft-v0", False)):
            st, _, _ = self.call("POST", "/api/v1/bookings", body=self.booking(consent_version=version))
            self.assertEqual(st == 201, ok, (version, st))

    # ---------- GET ----------
    def test_health_and_services(self):
        st, body, _ = self.call("GET", "/api/v1/health")
        self.assertEqual((st, body), (200, {"status": "ok"}))
        for lang in ("th", "en", "lo", "zh", "lo-LA,lo;q=0.9"):
            st, body, _ = self.call("GET", "/api/v1/services", headers={"Accept-Language": lang})
            self.assertEqual(st, 200)
            self.check("/services", "get", 200, body)
            self.assertEqual([s["id"] for s in body], ["mock-general", "mock-referral", "mock-phone-only"])
        st, en, _ = self.call("GET", "/api/v1/services", headers={"Accept-Language": "en"})
        st, zh, _ = self.call("GET", "/api/v1/services", headers={"Accept-Language": "zh"})
        self.assertTrue(en[0]["name"].startswith("[Sample]"))
        self.assertTrue(zh[0]["name"].startswith("[ตัวอย่าง]"))  # falls back to Thai
        self.assertEqual(en[1]["visit_modes"], ["clinic_telemedicine", "hospital_in_person"])
        self.assertNotIn("visit_modes", en[0])

    def test_slots(self):
        st, body, _ = self.call("GET", f"/api/v1/slots?service_id=mock-general&date={self.day}")
        self.assertEqual(st, 200)
        self.check("/slots", "get", 200, body)
        self.assertEqual(len(body), 24)
        self.assertTrue(body[0]["start"].endswith("+07:00"))
        st, body, _ = self.call("GET", f"/api/v1/slots?service_id=mock-phone-only&date={self.day}")
        self.assertEqual((st, body), (200, []))
        for query, status in (("service_id=nope&date=2030-01-01", 404), ("service_id=mock-general&date=2030-13-01", 400),
                              ("service_id=mock-general", 400), ("date=2030-01-01", 400),
                              ("service_id=mock-general&date=20300101", 400)):
            st, body, _ = self.call("GET", "/api/v1/slots?" + query)
            self.assertEqual(st, status, query)
            self.check("/slots", "get", status, body)

    # ---------- bookings ----------
    def test_booking_created_pending_without_personal_data(self):
        st, body, hdrs = self.call("POST", "/api/v1/bookings", self.booking(note="  "))
        self.assertEqual(st, 201)
        self.check("/bookings", "post", 201, body)
        self.assertEqual(body["status"], "pending")
        self.assertRegex(body["reference"], r"^BKN-[2-9A-HJ-NP-Z]{5}$")
        text = json.dumps(body, ensure_ascii=False)
        self.assertNotIn(SECRET_NAME, text)
        self.assertNotIn("5555", text)
        self.assertEqual(hdrs["Cache-Control"], "no-store")
        conn = db.connect(self.settings.db_path)
        row = conn.execute("SELECT * FROM bookings").fetchone()
        self.assertEqual((row["name"], row["phone"], row["note"], row["status"]), (SECRET_NAME, SECRET_PHONE, None, "pending"))
        conn.close()

    def test_slot_taken_then_409(self):
        body = self.booking()
        self.assertEqual(self.call("POST", "/api/v1/bookings", body)[0], 201)
        st, err, _ = self.call("POST", "/api/v1/bookings", body)
        self.assertEqual(st, 409)
        self.check("/bookings", "post", 409, err)
        self.assertEqual((err["error"]["code"], err["error"]["field"]), ("slot_unavailable", "slot_start"))
        st, slots, _ = self.call("GET", f"/api/v1/slots?service_id=mock-general&date={self.day}")
        self.assertFalse(next(s for s in slots if s["start"] == body["slot_start"])["available"])

    def test_same_instant_other_offset_matches_slot(self):
        body = self.booking()
        utc = datetime.fromisoformat(body["slot_start"]).astimezone(db.timezone.utc).isoformat().replace("+00:00", "Z")
        st, res, _ = self.call("POST", "/api/v1/bookings", dict(body, slot_start=utc))
        self.assertEqual(st, 201)
        self.assertEqual(res["slot_start"], body["slot_start"])

    def test_parallel_requests_take_one_place_only(self):
        body = self.booking()
        results = []
        threads = [threading.Thread(target=lambda: results.append(self.call("POST", "/api/v1/bookings", body)[0]))
                   for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(results), [201] + [409] * 7)

    def test_visit_modes(self):
        st, body, _ = self.call("POST", "/api/v1/bookings", self.booking(service="mock-referral"))
        self.assertEqual((st, body["error"]["field"]), (400, "visit_mode"))
        st, body, _ = self.call("POST", "/api/v1/bookings", self.booking(service="mock-referral", visit_mode="clinic_telemedicine"))
        self.assertEqual(st, 201)
        self.check("/bookings", "post", 201, body)
        self.assertEqual(body["visit_mode"], "clinic_telemedicine")
        st, body, _ = self.call("POST", "/api/v1/bookings", self.booking(visit_mode="hospital_in_person"))
        self.assertEqual((st, body["error"]["field"]), (400, "visit_mode"))

    def test_booking_validation(self):
        cases = [
            ({"name": " "}, "validation_error", "name"),
            ({"name": "x" * 101}, "validation_error", "name"),
            ({"phone": "+" * 9}, "validation_error", "phone"),
            ({"phone": "08-1234-5678"}, "validation_error", "phone"),
            ({"preferred_language": "fr"}, "validation_error", "preferred_language"),
            ({"note": "x" * 501}, "validation_error", "note"),
            ({"slot_start": "2030-01-07T09:00:00"}, "validation_error", "slot_start"),
            ({"service_id": "mock-phone-only"}, "validation_error", "service_id"),
            ({"service_id": "nope"}, "validation_error", "service_id"),
            ({"consent_pdpa": False}, "consent_required", "consent_pdpa"),
            ({"consent_pdpa": "true"}, "consent_required", "consent_pdpa"),
            ({"consent_version": "old-v"}, "consent_required", "consent_version"),
        ]
        for change, code, field in cases:
            st, body, _ = self.call("POST", "/api/v1/bookings", dict(self.booking(), **change),
                                    headers={"Accept-Language": "en"})
            self.assertEqual((st, body["error"]["code"], body["error"]["field"]), (400, code, field), change)
            self.check("/bookings", "post", 400, body)
            self.assertNotIn(SECRET_NAME, json.dumps(body))
        st, body, _ = self.call("POST", "/api/v1/bookings", dict(self.booking(), slot_start="2030-01-07T03:00:00+07:00"))
        self.assertEqual((st, body["error"]["code"]), (409, "slot_unavailable"))
        for raw in (b"not json", b"[1,2]", b"x" * 20000):
            self.assertEqual(self.call("POST", "/api/v1/bookings", raw=raw)[0], 400)

    def test_past_slot_unavailable(self):
        conn = db.connect(self.settings.db_path)
        past = db.now().date() - timedelta(days=2)
        db.open_slots(conn, "mock-general", past, time(9), time(10))
        conn.close()
        st, slots, _ = self.call("GET", f"/api/v1/slots?service_id=mock-general&date={past}")
        self.assertTrue(slots and not any(s["available"] for s in slots))
        st, body, _ = self.call("POST", "/api/v1/bookings", dict(self.booking(), slot_start=slots[0]["start"]))
        self.assertEqual(st, 409)

    # ---------- leads ----------
    def test_leads(self):
        base = dict(name=SECRET_NAME, topic="booking", consent_pdpa=True, consent_version="privacy-bkn-2026-12-13")
        for extra in ({"phone": SECRET_PHONE}, {"line_id": "synthetic.line"},
                      {"phone": SECRET_PHONE, "line_id": "x", "message": " ", "source_page": "/contact/?topic=booking&x=1"}):
            st, body, _ = self.call("POST", "/api/v1/leads", dict(base, **extra))
            self.assertEqual(st, 201)
            self.check("/leads", "post", 201, body)
            self.assertEqual(list(body), ["id"])
        conn = db.connect(self.settings.db_path)
        self.assertEqual(conn.execute("SELECT source_page FROM leads WHERE source_page IS NOT NULL").fetchone()[0], "/contact/")
        conn.close()
        for extra, field in (({}, "phone"), ({"line_id": " "}, "line_id"), ({"phone": "123"}, "phone"),
                             ({"phone": SECRET_PHONE, "topic": "x"}, "topic"),
                             ({"phone": SECRET_PHONE, "message": "x" * 1001}, "message")):
            st, body, _ = self.call("POST", "/api/v1/leads", dict(base, **extra))
            self.assertEqual((st, body["error"]["field"]), (400, field), extra)
            self.check("/leads", "post", 400, body)

    def test_lead_reply_language(self):
        """T-219 round 7: optional reply_language th / en / lo is stored for staff; anything else is refused."""
        base = dict(name=SECRET_NAME, phone=SECRET_PHONE, topic="other", consent_pdpa=True,
                    consent_version="privacy-bkn-2026-12-13b")
        ids = {}
        for lang in ("th", "en", "lo", None):
            body = dict(base) if lang is None else dict(base, reply_language=lang)
            st, out, _ = self.call("POST", "/api/v1/leads", body)
            self.assertEqual(st, 201, lang)
            self.assertEqual(list(out), ["id"])                     # never echoed back
            ids[out["id"]] = lang
        for bad in ("zh", "TH", "", 1, ["th"], "th\n"):
            st, out, _ = self.call("POST", "/api/v1/leads", dict(base, reply_language=bad))
            self.assertEqual((st, out["error"]["field"]), (400, "reply_language"), bad)
            self.check("/leads", "post", 400, out)
        conn = db.connect(self.settings.db_path)
        stored = dict(conn.execute("SELECT id, reply_language FROM leads").fetchall())
        conn.close()
        self.assertEqual(stored, ids)

    # ---------- cross-cutting ----------
    def test_rate_limit(self):
        app = App(Settings(db_path=self.settings.db_path, rate_limit=2, rate_window=60))
        self.app = app
        lead = dict(name="SYNTHETIC", topic="other", line_id="x", consent_pdpa=True, consent_version="privacy-bkn-2026-12-13")
        codes = [self.call("POST", "/api/v1/leads", lead)[0] for _ in range(3)]
        self.assertEqual(codes, [201, 201, 429])
        st, body, hdrs = self.call("POST", "/api/v1/leads", lead, headers={"Accept-Language": "lo"})
        self.check("/leads", "post", 429, body)
        self.assertEqual(hdrs["Retry-After"], "60")
        self.assertEqual(self.call("GET", "/api/v1/health")[0], 200)  # reads are not limited

    def test_cors_and_unknown(self):
        _, _, hdrs = self.call("GET", "/api/v1/health", headers={"Origin": "https://example.test"})
        self.assertEqual(hdrs["Access-Control-Allow-Origin"], "https://example.test")
        _, _, hdrs = self.call("GET", "/api/v1/health", headers={"Origin": "https://evil.test"})
        self.assertNotIn("Access-Control-Allow-Origin", hdrs)
        self.assertEqual(self.call("OPTIONS", "/api/v1/bookings", headers={"Origin": "https://example.test"})[0], 204)
        for method, path in (("GET", "/api/v1/nope"), ("DELETE", "/api/v1/bookings"), ("GET", "/other")):
            st, body, _ = self.call(method, path)
            self.assertEqual((st, body["error"]["code"]), (404, "not_found"))

    def test_no_free_text_is_accepted_or_stored(self):
        """PDPA (no symptom free text): note and message are refused unless absent or blank."""
        st, body, _ = self.call("POST", "/api/v1/bookings", self.booking(note="SYNTHETIC-SYMPTOM"))
        self.assertEqual((st, body["error"]["code"], body["error"].get("field")), (400, "validation_error", "note"))
        lead = dict(name=SECRET_NAME, phone=SECRET_PHONE, topic="other", consent_pdpa=True,
                    consent_version="privacy-bkn-2026-12-13b")
        st, body, _ = self.call("POST", "/api/v1/leads", dict(lead, message="SYNTHETIC-SYMPTOM"))
        self.assertEqual((st, body["error"]["code"], body["error"].get("field")), (400, "validation_error", "message"))
        self.assertEqual(self.call("POST", "/api/v1/leads", dict(lead, message="  "))[0], 201)
        conn = db.connect(self.settings.db_path)
        self.assertEqual(conn.execute("SELECT count(*) FROM leads WHERE message IS NOT NULL").fetchone()[0], 0)
        conn.close()

    def test_rate_limit_keys_on_the_proxy_appended_address(self):
        self.settings.trust_proxy = True
        client = self.app._client({"HTTP_X_FORWARDED_FOR": "1.2.3.4, 203.0.113.9", "REMOTE_ADDR": "10.0.0.1"})
        self.assertEqual(client, "203.0.113.9")

    def test_alerts_only_send_generated_references_when_configured(self):
        from queue import Queue

        sent = Queue()
        with patch("api.app._line_push", side_effect=lambda *args: sent.put(args)) as push:
            self.assertEqual(self.call("POST", "/api/v1/bookings", self.booking())[0], 201)
            push.assert_not_called()
            os.environ.update(BKN_LINE_CHANNEL_TOKEN="test-token", BKN_LINE_STAFF_TO="test-to")
            with self.assertLogs("bkn.api", level="INFO") as logs:
                st, booking, _ = self.call("POST", "/api/v1/bookings", self.booking())
                self.assertEqual(st, 201)
                ref = booking["reference"]
                self.assertEqual(sent.get(timeout=2), ("test-token", "test-to", f"คำขอนัดใหม่ (รอยืนยัน) {ref}", ref))
                st, lead, _ = self.call("POST", "/api/v1/leads", dict(
                    name=SECRET_NAME, phone=SECRET_PHONE, line_id="synthetic.line", topic="checkup-package",
                    consent_pdpa=True, consent_version="privacy-bkn-2026-12-13b"))
                self.assertEqual(st, 201)
                ident = lead["id"]
                self.assertEqual(sent.get(timeout=2), ("test-token", "test-to", f"คำขอติดต่อกลับใหม่ {ident}", ident))
            self.assertEqual([r.getMessage() for r in logs.records], [f"new booking {ref}", f"new lead {ident}"])
            self.assertEqual(push.call_count, 2)

    def test_control_and_format_characters_are_refused(self):
        """T-219 round 4: terminal escapes, line breaks, zero-width and bidi marks (Unicode Cc/Cf) are refused in
        every text field with a 400 that names the field, and nothing is stored. Synthetic values only."""
        self.app.limiter.limit = 0  # sixty refused writes in a row: this test is not about the rate limit
        bad = ("\x1b[2J", "\n", "\r", "\t", "\x00", "\x7f", "\u0085", "\u200b", "\u200e", "\u202e", "\u2066", "\ufeff")
        lead = dict(name=SECRET_NAME, phone=SECRET_PHONE, topic="other", consent_pdpa=True,
                    consent_version="privacy-bkn-2026-12-13b")
        for ch in bad:
            for key in ("name", "service_id"):
                body = self.booking()
                body[key] = body[key][:4] + ch + body[key][4:]
                st, out, _ = self.call("POST", "/api/v1/bookings", body)
                self.assertEqual((st, out["error"]["code"], out["error"]["field"]), (400, "validation_error", key), (key, ch))
                self.check("/bookings", "post", 400, out)
            for key, value in (("name", "SYNTH" + ch + "ETIC"), ("line_id", "synthetic" + ch + ".line"),
                               ("source_page", "/contact/" + ch)):
                st, out, _ = self.call("POST", "/api/v1/leads", dict(lead, **{key: value}))
                self.assertEqual((st, out["error"]["code"], out["error"]["field"]), (400, "validation_error", key), (key, ch))
        conn = db.connect(self.settings.db_path)
        self.assertEqual(conn.execute("SELECT (SELECT count(*) FROM bookings) + (SELECT count(*) FROM leads)").fetchone()[0], 0)
        conn.close()
        # Thai and Lao letters, including combining vowel and tone marks (category Mn), stay accepted.
        st, _, _ = self.call("POST", "/api/v1/leads", dict(lead, name="ทดสอบ สังเคราะห์ ທົດສອບ"))
        self.assertEqual(st, 201)

    def test_staff_listing_escapes_stored_values(self):
        """Rows written before the check, or by hand, still cannot drive the staff terminal or fake a line."""
        import contextlib
        from api.__main__ import main, shown
        self.assertEqual(shown(None), "-")
        self.assertEqual(shown("ทดสอบ ທົດສອບ"), "ทดสอบ ທົດສອບ")
        self.assertEqual(shown("A\x1b[31mB\nLEAD | C\u202e\\"), "A\\x1b[31mB\\x0aLEAD \\| C\\u202e\\\\")
        conn = db.connect(self.settings.db_path)
        conn.execute("INSERT INTO leads (id, name, phone, line_id, topic, message, source_page, consent_version, created_at) "
                     "VALUES ('L-SYNTH', ?, NULL, 'x', 'other', NULL, NULL, 'v', '2030-01-01T00:00:00+07:00')",
                     ("SYNTHETIC\x1b[2J\nBOOKING | FAKE",))
        conn.commit()
        conn.close()
        out = io.StringIO()
        with patch.dict(os.environ, BKN_DB_PATH=self.settings.db_path), contextlib.redirect_stdout(out):
            main(["list"])
        text = out.getvalue()
        self.assertNotIn("\x1b", text)
        self.assertEqual(text.count("\n"), 1, text)
        self.assertIn("SYNTHETIC\\x1b[2J\\x0aBOOKING \\| FAKE", text)

    def test_staff_lead_status_and_listing(self):
        """T-219 round 6: staff mark a lead contacted or closed; `list` hides closed leads unless --all. Synthetic data."""
        import contextlib
        from api.__main__ import main
        conn = db.connect(self.settings.db_path)
        for lead_id, name in (("L-SYNTH001", "SYNTHETIC-ONE"), ("L-SYNTH002", "SYNTHETIC-TWO"), ("L-SYNTH003", "SYNTHETIC-THREE")):
            conn.execute("INSERT INTO leads (id, name, phone, line_id, topic, message, source_page, consent_version, created_at) "
                         "VALUES (?, ?, '+856 20 5555 0000', NULL, 'other', NULL, NULL, 'v', '2030-01-01T00:00:00+07:00')",
                         (lead_id, name))
        conn.close()

        def run(*argv):
            out = io.StringIO()
            with patch.dict(os.environ, BKN_DB_PATH=self.settings.db_path), contextlib.redirect_stdout(out):
                main(list(argv))
            return out.getvalue()

        self.assertEqual(run("set-lead-status", "L-SYNTH002", "contacted"), "updated\n")
        self.assertEqual(run("set-lead-status", "L-SYNTH003", "closed"), "updated\n")
        self.assertEqual(run("set-lead-status", "L-NOPE0000", "closed"), "no lead with that id\n")
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run("set-lead-status", "L-SYNTH001", "deleted")      # only contacted | closed
        listed = run("list")
        self.assertIn("LEAD | L-SYNTH001 | new | other | SYNTHETIC-ONE | +856 20 5555 0000 | - | - | - | ", listed)  # line_id, reply_language, message
        self.assertIn("LEAD | L-SYNTH002 | contacted | other | SYNTHETIC-TWO", listed)
        self.assertNotIn("SYNTHETIC-THREE", listed)
        everything = run("list", "--all")
        self.assertIn("LEAD | L-SYNTH003 | closed | other | SYNTHETIC-THREE", everything)
        self.assertEqual(everything.count("LEAD | "), 3)
        conn = db.connect(self.settings.db_path)
        rows = dict(conn.execute("SELECT id, status FROM leads").fetchall())
        conn.close()
        self.assertEqual(rows, {"L-SYNTH001": "new", "L-SYNTH002": "contacted", "L-SYNTH003": "closed"})

    def test_staff_status_never_overbooks(self):
        """T-219 round 9: a cancelled booking cannot be confirmed again once its capacity-1 slot is taken. Synthetic data."""
        import contextlib
        from api.__main__ import main

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            code = 0
            with patch.dict(os.environ, BKN_DB_PATH=self.settings.db_path), contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(err):
                try:
                    main(list(argv))
                except SystemExit as e:
                    code = e.code
            return code, out.getvalue(), err.getvalue()

        body = self.booking()
        st, first, _ = self.call("POST", "/api/v1/bookings", body)
        self.assertEqual(st, 201)
        conn = db.connect(self.settings.db_path)
        self.assertEqual(conn.execute("SELECT s.capacity FROM slots s JOIN bookings b ON b.slot_id = s.id "
                                      "WHERE b.reference = ?", (first["reference"],)).fetchone()[0], 1)
        conn.close()
        self.assertEqual(run("set-status", first["reference"], "cancelled"), (0, "updated\n", ""))
        st, second, _ = self.call("POST", "/api/v1/bookings", body)          # the freed place is taken again
        self.assertEqual(st, 201)
        code, out, err = run("set-status", first["reference"], "confirmed")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("slot is already full", err)
        self.assertEqual(run("set-status", second["reference"], "confirmed"), (0, "updated\n", ""))
        self.assertEqual(run("set-status", "BKN-NOPE0", "confirmed"), (0, "no booking with that reference\n", ""))
        conn = db.connect(self.settings.db_path)
        rows = dict(conn.execute("SELECT reference, status FROM bookings").fetchall())
        conn.close()
        self.assertEqual(rows, {first["reference"]: "cancelled", second["reference"]: "confirmed"})
        self.assertEqual(sum(v != "cancelled" for v in rows.values()), 1, "never more active bookings than capacity")

    def test_dev_server_never_serves_outside_the_site_folder(self):
        """T-219 round 9: `serve --site` answers 404 for any path that resolves outside the site folder."""
        from api.__main__ import site_app
        base = Path(self.tmp.name)
        site = base / "site"
        (site / "inner").mkdir(parents=True)
        (site / "index.html").write_text("HOME", encoding="utf-8")
        (site / "404.html").write_text("NOT FOUND PAGE", encoding="utf-8")
        (site / "inner" / "a.txt").write_text("INSIDE", encoding="utf-8")
        (base / "private").mkdir()
        (base / "private" / "secret.txt").write_text("SYNTHETIC-SECRET", encoding="utf-8")
        (base / "site-evil").mkdir()
        (base / "site-evil" / "x.txt").write_text("SYNTHETIC-SECRET", encoding="utf-8")
        try:
            (site / "link").symlink_to(base / "private", target_is_directory=True)
        except OSError:
            pass
        handler = site_app(self.app, site)

        def get(path):
            out = {}
            body = b"".join(handler({"REQUEST_METHOD": "GET", "PATH_INFO": path},
                                    lambda status, headers: out.update(status=status)))
            return out["status"], body.decode()

        self.assertEqual(get("/inner/a.txt"), ("200 OK", "INSIDE"))
        self.assertEqual(get("/"), ("200 OK", "HOME"))
        for path in ("/../private/secret.txt", "/inner/../../private/secret.txt", "/../site-evil/x.txt",
                     "/link/secret.txt", "/missing.html", str(base / "private" / "secret.txt")):
            status, text = get(path)
            self.assertEqual(status, "404 Not Found", path)
            self.assertEqual(text, "NOT FOUND PAGE", path)
            self.assertNotIn("SYNTHETIC-SECRET", text)

    def test_json_content_type_is_required(self):
        """Writes must say they are JSON: anything else (a plain HTML form post, no header) gets 415."""
        for ctype in (None, "", "text/plain", "application/x-www-form-urlencoded", "multipart/form-data; boundary=x"):
            for lang, words in (("th", "JSON"), ("en", "JSON"), ("lo", "JSON")):
                st, body, _ = self.call("POST", "/api/v1/bookings", self.booking(), content_type=ctype,
                                        headers={"Accept-Language": lang})
                self.assertEqual((st, body["error"]["code"]), (415, "unsupported_media_type"), ctype)
                self.assertIn(words, body["error"]["message"])
        for ctype in ("application/json", "application/json; charset=utf-8", "Application/JSON"):
            self.assertEqual(self.call("POST", "/api/v1/bookings", self.booking(), content_type=ctype)[0], 201, ctype)
        conn = db.connect(self.settings.db_path)
        self.assertEqual(conn.execute("SELECT count(*) FROM bookings").fetchone()[0], 3)
        conn.close()

    def test_purge_and_migrate_twice(self):
        self.assertEqual(self.call("POST", "/api/v1/bookings", self.booking())[0], 201)
        conn = db.connect(self.settings.db_path)
        self.assertEqual(db.migrate(conn), [])
        conn.execute("UPDATE bookings SET created_at = '2000-01-01T00:00:00+07:00'")
        self.assertEqual(db.purge_older_than(conn, 30), (1, 0))
        conn.close()


class RateWindowDefaults(unittest.TestCase):
    """T-219 round 13: one default window everywhere, matching the pages' "try again in 1 minute"."""

    def test_default_window_is_60_seconds(self):
        self.assertEqual(Settings().rate_window, 60)
        self.assertEqual(Settings.from_env({}).rate_window, 60)


if __name__ == "__main__":
    unittest.main()
