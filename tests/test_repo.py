import tempfile
import unittest
from pathlib import Path
from check_repo import inspect, risky_file, valid_link


class Checks(unittest.TestCase):
    def test_patterns_without_credentials(self):
        self.assertTrue(risky_file(".env", b""))
        self.assertTrue(risky_file("source", b"gh" + b"p_" + 36 * b"x"))
        self.assertTrue(risky_file("settings", b"password=" + b"x" * 16))
        self.assertFalse(risky_file("doc.md", b"Never commit credentials"))
        # round 32: names with the key word after "_", JSON quotes, and the words token / secret
        for line in (b"export BKN_LINE_CHANNEL_TOKEN=" + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"LINE_CHANNEL_SECRET=" + b"0123456789abcdef" * 2,
                     b"DB_PASSWORD=" + b"hunter2hunter2xyz",
                     b'{"password": "' + b"hunter2hunter2xyz" + b'"}',
                     b"Authorization: Bearer " + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b'curl -H "Authorization: Bearer ' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'"',
                     b'os.environ["BKN_LINE_CHANNEL_TOKEN"] = "' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'"',
                     b'setenv("LINE_TOKEN", "' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'")',
                     b"token=" + b"Jx8kQ2mN7pR4sT9v" * 2 + b"&x=1",
                     # round 34: values with symbols, SECRET_KEY and :=
                     b'DB_PASSWORD="' + b"S3cure!Passw0rd#2026" + b'"',
                     b"password: " + b"Hunter2Hunter2Hunter2!",
                     b'client_secret = "' + b"p@ssw0rd-p@ssw0rd-1234" + b'"',
                     b"SECRET_KEY=" + b"django-insecure-$ab^cd(ef)gh*ij",
                     b'line_token := "' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'"',
                     # round 35: common key formats, a password in a URL, Basic auth and more key words
                     b"MAPS_KEY=" + b"AIza" + b"SyA1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7",
                     b"sk_" + b"live_" + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"xo" + b"xb-1234567890-" + b"Jx8kQ2mN7pR4sT9v",
                     b"https://admin:" + b"S3cret!pw@example.com",
                     b"Authorization: Basic " + b"YWRtaW46UzNjcmV0IXB3MTIzNDU2",
                     b"DB_PASS=" + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"PGPASS=" + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"credentials: " + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"auth_key = " + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"ey" + b"JhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"):
            self.assertTrue(risky_file("notes.md", line), line)
        for line in (b"token = os.environ.get('BKN_LINE_CHANNEL_TOKEN')", b"password: required", b"channel_secret=",
                     b"BKN_LINE_CHANNEL_TOKEN  | empty | the channel access token, from the host's secret store",
                     b'secret_key = os.environ.get("DJANGO_SECRET_KEY_VALUE")',
                     b"token = load_line_channel_token(settings_path)",
                     b'SECRET_PHONE = "SYNTHETIC-NAME-1234567"',
                     b"https://line.me/R/ti/p/@bknmuk", b"mailto:someone@example.com", b"bypass: none",
                     b"credentials: stored in the host's secret store only", b"Basic information about the clinic",
                     b"git@github.com:NUT-TZUMI/hosting-backup.git"):
            self.assertFalse(risky_file("notes.md", line), line)

    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            page = Path("nested/index.html")
            files = {"index.html", str(page)}
            ids = {"index.html": {"section"}}
            for url in ("../index.html#section", "https://example.org/", "tel:000"):
                self.assertTrue(valid_link(root, page, url, files, ids))
            for url in ("../index.html#absent", "missing.png", "../../outside", "https://"):
                self.assertFalse(valid_link(root, page, url, files, ids))

    def test_bad_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "index.html").write_text('<html><body><a href="gone">')
            errors = inspect(root, {"index.html"})
            self.assertIn("missing STATUS.md", errors)
            self.assertTrue(any(e.startswith("HTML ") for e in errors))
            self.assertIn("invalid or missing link in index.html", errors)
