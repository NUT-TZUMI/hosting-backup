"""Private form-to-SQLite integration. Only ephemeral keys and synthetic records."""
import json
import os
import ssl
import subprocess
import tempfile
import threading
import unittest
from contextlib import closing, contextmanager
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request, urlopen

from api import db
from api.__main__ import local_server
from api.app import Settings

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


@contextmanager
def running(server):
    with server:
        thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


class HttpsFixture(unittest.TestCase):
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
        self.settings = Settings(db_path=str(self.root / (self._testMethodName + ".sqlite")))
        env = patch.dict(os.environ, BKN_LINE_CHANNEL_TOKEN="", BKN_LINE_STAFF_TO="")
        env.start()
        self.addCleanup(env.stop)

    def server(self):
        return local_server(self.settings, "127.0.0.1", 0, SITE, self.cert, self.key)


class IntakeTest(HttpsFixture):
    def test_private_config_only_on_https_and_all_locales(self):
        with running(local_server(self.settings, "127.0.0.1", 0, SITE)) as port:
            with urlopen(f"http://127.0.0.1:{port}/booking/", timeout=5) as response:
                self.assertIn(b'<meta name="bkn-api-base" content="">', response.read())
        ctx = ssl.create_default_context(cafile=str(self.cert))
        with running(self.server()) as port:
            base = f"https://127.0.0.1:{port}"
            for prefix in ("/", "/lo/", "/en/"):
                for page in ("booking/", "contact/"):
                    req = Request(base + prefix + page, headers={"Host": "untrusted.invalid"})
                    with urlopen(req, timeout=5, context=ctx) as response:
                        html = response.read().decode()
                        self.assertEqual(html.count('<meta name="bkn-api-base" content="'), 1)
                        self.assertIn(f'<meta name="bkn-api-base" content="{base}/api/v1">', html)
                        self.assertNotIn("untrusted.invalid", html)

    def test_invalid_configuration_fails_before_opening_database(self):
        for host, site, cert, key in [
            ("0.0.0.0", SITE, self.cert, self.key),
            ("127.0.0.1", SITE, self.cert, None),
            ("127.0.0.1", SITE, None, self.key),
            ("127.0.0.1", self.root, None, None),
            ("127.0.0.1", SITE, self.cert, SITE / "key.pem"),
        ]:
            with self.assertRaises(ValueError):
                local_server(self.settings, host, 0, site, cert, key)
        self.assertFalse(Path(self.settings.db_path).exists())

    @unittest.skipUnless(os.environ.get("JSDOM_PATH"), "set JSDOM_PATH to run the JavaScript integration test")
    def test_forms_to_sqlite(self):
        day = db.now().date() + timedelta(days=1)
        if day.weekday() == 6:
            day += timedelta(days=1)
        with running(self.server()) as port:
            with closing(db.connect(self.settings.db_path)) as con:
                db.seed_demo(con, days=1, today=day)
            refs = json.loads(subprocess.check_output(
                ["node", str(ROOT / "tests/intake.cjs"), f"https://127.0.0.1:{port}", day.isoformat()],
                env={**os.environ, "NODE_EXTRA_CA_CERTS": str(self.cert)}, timeout=35))
        with closing(db.connect(self.settings.db_path)) as con:
            rows = con.execute("SELECT reference, visit_mode, slot_start, status, phone FROM bookings ORDER BY slot_start").fetchall()
            self.assertEqual(len(rows), 2)
            self.assertEqual([r["reference"] for r in rows], refs)
            self.assertEqual([r["visit_mode"] for r in rows], ["hospital_in_person", "clinic_telemedicine"])
            self.assertNotEqual(rows[0]["slot_start"], rows[1]["slot_start"])
            self.assertTrue(all(r["status"] == "pending" and r["phone"] == "+8560000000000" for r in rows))
            leads = con.execute("SELECT topic, status, source_page, phone FROM leads").fetchall()
            self.assertEqual([tuple(r) for r in leads], [("booking", "new", "/en/contact/", "+8560000000000")])
